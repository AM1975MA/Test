"""Reconcile the published 14 economic ET55 comparisons, including aliases."""
from audit import M, get, save, np, pd

def main():
    v=get('months')
    v['name']=v.market+'_'+v.group+'_'+v.model
    log=v.pivot(index='month',columns='name',values='logret').loc[M]
    tests=get('comparisons').query('primary')
    published=get('bands').query('family=="annual_log"').set_index(['comparison','block'])
    assert len(tests)==14 and published.index.is_unique and len(published)==42
    dx=12*(log[tests.left].to_numpy()-log[tests.right].to_numpy())
    np.testing.assert_allclose(dx.sum(axis=0)/12,tests.log_sum,atol=1.e-11,rtol=0.)
    assert np.all((dx==0).all(axis=0)==(tests.left==tests.right))
    generator=np.random.default_rng(551216)
    rows=[]
    for length in (6,3,12):
        start=generator.integers(len(M),size=(12000,(len(M)+length-1)//length))
        time=np.arange(len(M))
        months=(start[:,time//length]+time%length)%len(M)
        freq=np.zeros_like(months)
        np.add.at(freq,(np.arange(len(freq))[:,None],months),1)
        means=(freq@dx)/len(M)
        sd=means.std(axis=0,ddof=1)
        observed=dx.mean(axis=0)
        use=sd>1.e-14
        limit=np.quantile(np.max(np.abs((means[:,use]-observed[use])/sd[use]),axis=1),0.95)
        for tag,x,s in zip(tests.comparison,observed,sd):
            z=published.loc[(tag,length)]
            values=np.array([x,x-limit*s,x+limit*s])
            delta=max(abs(z[['estimate','low','high']].to_numpy(float)-values))
            assert delta<1.e-11 and z.identical==(s<=1.e-14)
            rows.append(dict(comparison=tag,block=length,annual_log=x,low=values[1],high=values[2],
                             identical=z.identical,error=delta))
    t=save(rows,'check_bands')
    print('ET55 economic bounds',len(t),'max absolute error',t.error.max())
if __name__=='__main__':main()
