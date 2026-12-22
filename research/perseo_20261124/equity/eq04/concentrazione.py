from ciclo import *
z=np.load(tmp/'simulazioni.npz')
q=np.load(tmp/'rank.npz')
months=np.flatnonzero((dates.year>=2024)&~dates.to_period('M').duplicated())
N=len(months)-1
rng=np.random.default_rng(20261222)
ixb=((rng.integers(0,N,(10000,(N+2)//3,1))+np.arange(3))%N).reshape(10000,-1)[:,:N]
rows=[];changes=[]
for s in ('WM','W'):
    for ref in ('L','TCM'):
        for bp in [15,30]:
            nav=lambda model:z['nav_'+model+'_10_'+str(bp)][months]
            g=np.diff(np.log(nav(s)))-np.diff(np.log(nav(ref)))
            ratio=np.expm1(g.sum())
            np.testing.assert_allclose(1+ratio,nav(s)[-1]/nav(ref)[-1])
            boot=np.expm1(g[ixb].sum(axis=1))
            loo=np.expm1(g.sum()-g)
            rows.append(dict(model=s,ref=ref,bps=bp,relative=ratio,low=np.quantile(boot,.025),high=np.quantile(boot,.975),
                best=dates[months[g.argmax()]].strftime('%Y-%m'),min_loo=loo.min(),max_loo=loo.max(),
                wins=(g>1e-6).sum(),losses=(g< -1e-6).sum(),flat=(abs(g)<=1e-6).sum()))
        for t,k in enumerate(ix[test]):
            a1=set(q[s][t,:10]);b1=set(q[ref][t,:10])
            if a1!=b1:
                h=ix[test[t+1]] if t+1<len(test) else len(dates)-1
                r=o[h]/o[k]-1
                changes.append(dict(model=s,ref=ref,date=dates[k],end=dates[h],
                    added=' '.join(sorted(names[list(a1-b1)])),omitted=' '.join(sorted(names[list(b1-a1)])),
                    gross_delta=r[list(a1)].mean()-r[list(b1)].mean()))
save(rows,'concentrazione')
save(changes,'scambi')
