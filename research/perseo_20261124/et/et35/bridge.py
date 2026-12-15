"""Verification against recorded Best values using the ET32 signal conventions."""
from accounts import *
def recheck(job):
    m,k,remove=job;c=load(m)
    w=np.full(82,np.nan);w[24:]=np.roll(get('conventions_weights').query("method=='et32' and market==@m").w.values,k)
    t=target(c,w);r=c.original.copy()
    if remove:
        ids=pd.Index(c.names).get_indexer(remove);assert min(ids)>=0
        for z in [t,r]:
            z[c.start:,c.cash]+=z[c.start:,ids].sum(1);z[c.start:,ids]=0
    x=simulate(c,t,c.dist);y=simulate(c,r,c.dist) if remove else c.unit
    return dict(market=m,k=k,remove='|'.join(remove),cagr=stats(x)['cagr'],mdd=stats(x)['mdd'],delta=stats(x)['cagr']-stats(y)['cagr'])
if __name__=='__main__':
    for m in M:load(m)
    tasks=[(m,k,[]) for m in M for k in range(58)]+[('USA',0,['XSD']),('TR',0,['IE00BQQP9G91','IE00BMC38736'])]
    with ProcessPoolExecutor(7) as pool:
        a=pd.DataFrame(pool.map(recheck,tasks))
    save(a,'bridge')
    for m,g in a.query("remove==''").groupby('market'):
        print(m,(g.cagr<g.cagr.iloc[0]).sum(),g.cagr.iloc[0],flush=True)
    print(a[a.k==0].to_string(index=False))
