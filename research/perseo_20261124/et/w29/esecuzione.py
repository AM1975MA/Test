"""Diagnosi dopo gli esiti. Stesse decisioni ex ante e nuove ipotesi di esecuzione."""
from calcolo29 import *
import individuale as ind
import risultati as stat
focus=['BP','N','CODA','RECUP','GRADI','FERMO','R']
def lav(g):
    rows=[]
    for m in M:
        with np.load(q23/f'distanze/{g}_I.npz') as dist:conto.carica(m)['dist']=dist[m]
        with np.load(p29/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
        mo=z['mo'];init,st,end=mo[[27,48,82]]
        dates=pd.DatetimeIndex(z['dates']);years=(dates[end]-dates[st]).days/365.2425
        with np.load(p29/f'run_{g}_{m}.npz') as x,np.load(p29/f'b_{g}_{m}.npz') as y,np.load(out/f'vig_{g}_{m}.npz') as parent,np.load(out/f'cap_{g}_{m}.npz') as cap:
            book=recipes(z,bank[m],x['shadow'],end)
            ix=np.zeros(len(dates),int);ix[st:end]=np.repeat(x['choices'][:,0],np.diff(mo[48:]))
            book['N']=tuple(np.array([book[name][j] for name in fixed])[ix,np.arange(len(dates))] for j in range(8))
            book['FERMO']=ind.recipes(z,bank[m],plan(z,'BP'),m,end)['FERMO']
            data={}
            for sc,(tag,lag,part) in enumerate([('vigilia',0,0.),('vig_rit',1,0.),('cap_rit',1,.1)]):
                for i,k in enumerate(focus):
                    ids,wt,mode,br,cp,shock,mult,shift=book[k]
                    base=ind if k=='FERMO' else sys.modules['calcolo29']
                    dist=base.Distance(m,br,mult,shift)
                    engine=base.limited if part else base.prev
                    v,f,limit=engine(m,ids,wt,mode,dist,cp,st,end,lag,15,10,1,part,shock)
                    if part:er=CAP.check(m,st,end,v,f,dist,lag,15,10,part)
                    else:er,_=C.check(m,st,end,v,f,dist,1,lag,15,10,part,m=='TR')
                    assert z['keep'][f['id']].all()
                    if k in ['BP','R']:
                        target=cap if part else parent
                        key=k+('_ritardo' if lag else '_base')
                        same(v,target[key]);same(f,target[key+'_ord'])
                    if sc==0:
                        old=(x if k!='FERMO' else y)[k+'_base']
                        _,zero,over,_=VG.exceed(old,m)
                    else:zero=over=0
                    _,zz,oo,_=VG.exceed(f,m)
                    if part:assert not (zz or oo)
                    cagr=100*((v[-1]/v[0])**(1/years)-1)
                    dd=stat.depth(v).min()
                    if k=='BP':c0,d0=cagr,dd
                    rows.append([m,g,k,tag,cagr,dd,cagr-c0,dd-d0,len(f),er,zero,over,zz,oo,limit[5] if part else 0])
                    data[k+'_'+tag]=v;data[k+'_'+tag+'_f']=f
        np.savez_compressed(p29/f'ex_{g}_{m}.npz',**data)
    print(g,flush=True)
    return rows
if __name__=='__main__':
    setup_market();VG.volume=CAP.market_volume
    bank={m:prices(m) for m in M}
    res=pool(lav)
    a=pd.DataFrame(sum(res,[]),columns='area gruppo metodo scenario CAGR maxDD dCAGR dmaxDD ordini errore senza_base oltre_base senza oltre in_coda'.split())
    assert len(a)==1953
    a.to_csv(p29/'esecuzione.csv',index=False,float_format='%.10g')
    a['ambito']=np.where(a.gruppo=='FULL','catalogo','panieri')
    a['entrambi']=(a.dCAGR>=-1.e-8)&(a.dmaxDD>1.e-8)
    agg=a.groupby(['area','ambito','metodo','scenario'])
    b=agg.median(numeric_only=True);b['entrambi']=agg.entrambi.sum()
    b.reset_index().to_csv(w/'esecuzione.csv',index=False,float_format='%.10g')
    print(len(a),a.errore.max())
