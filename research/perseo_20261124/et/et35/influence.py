"""Refit by deleting individual prior observations. No re-ranking of traded instruments."""
from accounts import *
from learn import dataset
@lru_cache(maxsize=1)
def source():
    s,y,_=dataset('signals32')
    return s[FEAT].values,y[['A','B']].values,s.index.get_level_values(1).to_numpy(),s.index
def run(job):
    m,mode,drop=job;c=load(m);X,Y,markets,index=source()
    w=np.full(82,np.nan);j=sorted(M).index(m)
    for i in range(24,82):
        idx=np.arange((i-1)*3)
        if drop>=0:idx=idx[idx!=drop]
        if mode in ('no_USA','no_TR'):idx=idx[markets[idx]!=mode[3:]]
        x=X[idx];y=Y[idx].copy();v=X[3*i+j]
        if mode=='scale':
            for src in M:
                mask=markets[idx]==src
                y[mask]/=y[mask].sum(1).mean()
        mu=x.mean(0);sd=x.std(0)
        z=np.clip((x-mu)/sd,-3,3);q=np.clip((v-mu)/sd,-3,3)-z.mean(0)
        z-=z.mean(0)
        a,b=np.maximum(0,y.mean(0)+q@np.linalg.solve(z.T@z+len(x)*np.eye(z.shape[1]),z.T@(y-y.mean(0))))
        w[i]=.5*a/(a+b) if a+b>0 else c.u.wa[c.bound[i]] if c.u.wa[c.bound[i]]<=.5 else 1.-c.u.wa[c.bound[i]]
    if mode=='pooled':assert np.max(abs(w[24:]-pred(m).w_pooled.values))<1e-10
    k0=24 if drop<0 else max(24,drop//3+2)
    if k0>24:assert np.max(abs(w[24:k0]-pred(m).w_pooled.values[:k0-24]))<1e-10
    x=simulate(c,target(c,w),c.dist)
    assert np.max(abs(x.nav[:c.bound[24]+1]-c.unit.nav[:c.bound[24]+1]))<1e-6
    logs=monthly(x)-monthly(c.unit);s=stats(x)
    tag=dict(market=m,mode=mode,source=index[drop][1] if drop>=0 else '',month=index[drop][0] if drop>=0 else '')
    return dict(**tag,**s,d_cagr=s['cagr']-stats(c.unit)['cagr'],pre24=logs[:24].sum(),since24=logs[24:].sum(),no3=np.sort(logs)[:-3].sum(),w_mean=w[24:].mean(),w_jun=w[53],w_jul=w[54],w_dec=w[59]),[dict(market=m,mode=mode,month=MONTH[k],w=w[k],edge=logs[k-24]) for k in range(24,82)] if mode!='drop' else []
if __name__=='__main__':
    for m in M:load(m);pred(m)
    idx=source()[-1];usa=idx.get_loc(('2022-01','USA'))
    jobs=[(m,r,-1 if r!='jan22' else usa) for m in M for r in ['pooled','no_USA','no_TR','scale','jan22']]
    jobs+=[('EU','drop',i) for i in range(80*3)]
    with ProcessPoolExecutor(7) as pool:
        out=list(pool.map(run,jobs,chunksize=3))
    save([x[0] for x in out],'influence_fit');save(sum([x[1] for x in out],[]),'influence_month')
    a=get('influence_fit');print(a.head(15)[['market','mode','cagr','mdd','pre24','since24','no3','w_mean','w_jun','w_jul','w_dec']].to_string(index=False))
    a=a.query("mode=='drop'");print(a.nlargest(6,'cagr')[['source','month','cagr','mdd']]);print(a.nsmallest(3,'cagr')[['source','month','cagr','mdd']])
