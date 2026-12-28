"""Dimensionamento con le ultime chiusure disponibili. Nessuna decisione ricavata dai volumi futuri."""
from base import *
text=src.replace('for i in (0,1):','for i in range(ids.shape[1]):')
old='target={j:floor(.95*val*desired[j]/op[k,j]) for j in union}'
assert old in text
text=text.replace(old,'''prev=cash+sum(num*pc[k,j] for j,num in pos.items())
                target={j:floor(.95*prev*desired[j]/pc[k,j]) for j in union}''')
a='records.append((k,j,delta,px,fee,0))'
assert a in text
text=text.replace(a,'''if delta>0 and delta*px+fee>cash+1.e-9:
                    blocked+=1
                    continue
                '''+a)
e=dict(conto.__dict__);exec(text,e);simprev=e['simula']
def exceed(f,m):
    i=f['day'].astype(int);j=f['id'].astype(int);qty=np.abs(f['qty'])
    ij,idx=np.unique(np.stack([i,j]),axis=1,return_inverse=True)
    total=np.bincount(idx.reshape(-1),weights=qty)
    v=volume[m][ij[0],ij[1]]
    return len(total),sum(~(v>0)),sum((v>0)&(total>v)),np.max(total[v>0]/v[v>0],initial=0)
def task(g):
    stats=[];data={}
    with np.load(q23/f'distanze/{g}_I.npz') as dist:
        for m in M:conto.carica(m)['dist']=dist[m]
    for m in M:
        keep=U[f'{g}_{m}_B']
        data={}
        for prefix,ls in [('',[*controls,*test]),('est_',['BA','BP','VA'])]:
            with np.load(out/f'{prefix}{g}_{m}.npz') as prev:
                mo=prev['mo'];st=mo[48];en=mo[-1];days=pd.DatetimeIndex(prev['dates'])
                years=(days[en]-days[st]).days/365.2425
                for tag in ls:
                    arr=[]
                    for field in A.fields:
                        v=prev[tag+'_'+field]
                        arr.append(np.pad(v,[(st,1)]+[(0,0)]*(v.ndim-1),mode='edge'))
                    ids,w,mode,br,cap,shock=arr
                    distance=A.Dist(m,br)
                    for sc in ['base','ritardo']:
                        lag,bp,slip,volume_limit=stress[sc]
                        vs,f=run(m,arr,st,en,sc)
                        key=tag+'_'+sc
                        same(vs,prev[key]);same(f,prev[key+'_ord'])
                        nav,ff,denied=simprev(m,ids,w,mode,distance,cap,st,en,lag=lag,bp=bp,slip=slip,volume=volume_limit,intere=1,shock=shock)
                        err,cash=C.check(m,st,en,nav,ff,distance,1,lag,bp,slip,volume_limit,m=='TR')
                        assert keep[ff['id']].all()
                        data[key]=nav;data[key+'_ord']=ff
                        rate=lambda v:100*((v[-1]/v[0])**(1/years)-1)
                        stats.append([g,m,tag,sc,rate(vs),rate(nav),rate(nav)-rate(vs),100*(nav/np.maximum.accumulate(nav)-1).min(),nav[-1],len(ff),denied,*exceed(f,m),*exceed(ff,m),err,cash])
        np.savez_compressed(out/f'vig_{g}_{m}.npz',**data)
    print(g,flush=True)
    return stats
if __name__=='__main__':
    volume={}
    for m in M:
        days=pd.DatetimeIndex(conto.carica(m)['dates'])
        conto.griglia(m,m=='TR')
        if m=='TR':
            with np.load(root/'conto_TR/barre.npz') as z:volume[m]=z['raw'][:,:,4].copy()
        else:
            with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as z:
                ii=pd.DatetimeIndex(z['dates']).get_indexer(days);assert ii.min()>=0
                volume[m]=z['volume'][ii]
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        res=pool.map(task,groups,chunksize=1)
    f=pd.DataFrame(sum(res,[]),columns='gruppo area metodo scenario apertura vigilia delta DD_vigilia saldo ordini rifiuti giornate_titolo vol_assente oltre multiplo giornate_vig vol_assente_vig oltre_vig multiplo_vig err cassa'.split())
    assert len(f)==3534 and f.err.max()<1e-6 and f.cassa.min()>-1e-6
    f.to_csv(out/'vigilia.csv',index=False,float_format='%.16g')
    f['ambito']=np.where(f.gruppo=='FULL','catalogo','panieri')
    f.groupby(['area','ambito','metodo','scenario']).median(numeric_only=True).reset_index().to_csv(root/'W28/vigilia.csv',index=False,float_format='%.11g')
    print(len(f),f.err.max(),f.cassa.min())
