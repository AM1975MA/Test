from common import *
sys.path.insert(0,'data/fonte/x1')
from criteri import S,eta
from motore import prepara
def load(f):
    with np.load(f) as z:return dict(z)
def plan(m):
    e=load(f'data/sim8/{m}_mercato.npz')
    z=load(f'data/sim13r/{m}_piani.npz')
    ids,w,q=[z['FULL_Z_'+k] for k in ['ids','w','q']]
    return e,ids,w,q
def prepare():
    items={};info=[]
    for m in areas:
        e,ids,w,q=plan(m);op=e['op'];ok=e['ok'];d=e['div']
        keys={};j0=None
        for h,pair in enumerate(ids):
            active=w[h].min()>0 and max(pair)<op.shape[1] and pair[0]!=pair[1]
            if not active:j0=None;continue
            if tuple(pair)==j0 and h not in e['mo']:continue
            j0=tuple(pair)
            if h<64:continue
            ix=np.arange(h-63,h)
            if not np.all(ok[ix[0]-1:h][:,pair]):continue
            r=(op[ix][:,pair]+d[ix][:,pair])/op[ix-1][:,pair]-1
            if not np.isfinite(r).all() or min(r.std(0))<=0:continue
            cv=np.cov(r.T)
            if np.linalg.eigvalsh(cv).min()<=1.e-14:continue
            key=f'{m}_{h}';items[key]=('risk_parity',dict(covariance=cv.tolist()))
            inv=1/np.sqrt(np.diag(cv));info.append([key,m,h,inv[0]/inv.sum(),cv[0,1]/np.sqrt(cv.diagonal().prod())])
    pd.DataFrame(info,columns='id area h analytic rho'.split()).to_csv(P/'pesi.csv',index=False)
    req('tc06',items);print('Matrice per aggiornamento',len(items))
def finish():
    resp=answers('tc06');p=pd.read_csv(P/'pesi.csv')
    p['tc']=p.id.map({k:v.get('weights',[np.nan])[0] for k,v in resp.items()})
    p['errore']=(p.tc-p.analytic).abs()
    print(p.groupby('area').errore.agg(['max','size','count']),flush=True)
    write(p.groupby('area').errore.agg(['max','size','count']).reset_index(),'tc06_check')
    p.to_csv(P/'verifica_rp.csv',index=False)
    assert p.errore.max()<1.e-5 and p.tc.notna().all()
    rows=[];ci=[];years=[]
    for m in areas:
        e,ids,w,q=plan(m);idx,mo=dates(m);n=len(idx);end=n-1
        with np.load(f'data/orig/run/{m}_piani.npz') as z:mode,br,cp,shock=tuple(z['FULL_'+k] for k in ['mode','br','cap','shock'])
        with np.load('data/orig/work/W31/privato/distanze/FULL_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        sim=prepara(e,tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,),e['vol'])
        weights={'base':w,'RP':w.copy(),'pari':w.copy()};last=None;target=None
        lookup=p[p.area==m].set_index('h').tc.to_dict();eligible=used=0
        for h,pair in enumerate(ids):
            if w[h].min()<=0 or max(pair)>=e['op'].shape[1] or pair[0]==pair[1]:
                last=None;target=None;continue
            if tuple(pair)!=last or h in mo:target=lookup.get(h)
            last=tuple(pair);eligible+=1;mass=w[h].sum()
            weights['pari'][h]=mass*.5
            if target is not None:
                weights['RP'][h]=mass*np.array([target,1-target]);used+=1
        for wt in weights.values():np.testing.assert_allclose(wt.sum(1),w.sum(1),atol=1.e-12)
        S0=q.sum(1);a=np.minimum(1.5*q[:,1],S0);I=np.column_stack([S0-a,a])
        book={};diff={};book.update(weights)
        for k,qq in [('Z',q),('I150',I)]:
            for sc,(lag,part,bp,slip) in S.items():
                for label,wt in weights.items():
                    y,o,logs,c=sim(m,ids,wt,mode,dist,cp,0,end,lag=lag,bp=bp,slip=slip,intere=1,volume=part,shock=shock,
                            variante='E',vincolo='J',quote=qq,bm=int(e['bm']),margine_asta=np.broadcast_to(0.,e['op'].shape))
                    assert (y>0).all() and (o['qty']==np.trunc(o['qty'])).all()
                    np.testing.assert_allclose(o['fee'],1+abs(o['price']*o['qty'])*bp/1e4)
                    x=np.diff(np.log(y[mo]));dd=(y/np.maximum.accumulate(y)-1).min()
                    st=((eta(y)>=63)&(np.arange(n)>mo[24])&(np.arange(n)<=mo[60])).sum()
                    if label=='base':
                        with np.load(f'g5priv/{m}_FULL_G5E.npz') as z:
                            np.testing.assert_allclose(y,z[sc+k],rtol=0,atol=1.e-6)
                            np.testing.assert_array_equal(o,z[sc+k+'o'])
                        by=y.copy();bd=dd;bx=x;bst=st
                    else:diff[(k,sc,label)]=(x-bx)*1e4
                    for year in range(2020,2027):
                        b=idx[mo[:-1]].year==year
                        years.append([m,k,sc,label,year,b.sum(),np.expm1(x[b].sum()),np.expm1((x-bx)[b].sum())])
                    zkey=f'{k}_{sc}_{label}';book[zkey]=y;book[zkey+'_ordini']=o
                    rows.append(dict(area=m,rif=k,scenario=sc,metodo=label,eleggibili=eligible,rp=used,variazioni=int((np.abs(wt-w).max(1)>1.e-8).sum()),
                            saldo=y[-1],rel_pct=100*(y[-1]/by[-1]-1),dd_pct=100*dd,delta_dd_pp=100*(dd-bd),
                            stallo=st,delta_stallo=st-bst,ordini=len(o),commissioni=o['fee'].sum(),vol=ret(y).std(ddof=1)*np.sqrt(252),
                            cagr=100*((y[-1]/y[0])**(365.2425/(idx[-1]-idx[0]).days)-1)))
        np.savez_compressed(P/f'tc06_{m}.npz',**book)
        for (k,sc,l),mu,lo,hi,pv,reps in zip(diff,*bands(np.column_stack(list(diff.values())),6)):
            ci.append(dict(area=m,rif=k,scenario=sc,metodo=l,log_pb_mese=mu,inf=lo,sup=hi,p_max=pv))
        print(m,used,eligible,flush=True)
    z=pd.DataFrame(rows).merge(pd.DataFrame(ci),how='left')
    write(z,'tc06');write(pd.DataFrame(years,columns='area rif scenario metodo anno mesi rendimento relativo'.split()),'tc06_anni')
    print(z.query("scenario=='c1'")[['area','rif','metodo','saldo','rel_pct','delta_dd_pp','delta_stallo','ordini','log_pb_mese','inf','sup']].round(2).to_string(index=False))
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else finish()
