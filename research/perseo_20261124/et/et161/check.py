from fit import *
train=pd.read_csv(D/'train.csv')
assert len(train)==918 and (train['last']<train.date).all()
for m in ['USA','EU','TR']:
 z=dict(np.load(D/(m+'.npz')))
 i=z['i'];j=z['j'];day=z['day'];dates=day[i]
 assert np.isfinite(z['p']).all()
 assert len(np.unique(i.astype('int64')*len(z['tick'])+j))==len(i)
 assert len(i)==dict(USA=50481,EU=75010,TR=668083)[m]
 assert (z['renew']).sum()==len(f[(f.market==m)&(f.date>='2024')])
 d,n,o,c,v=prices(m)
 assert np.array_equal(day,d.strftime('%Y-%m-%d').values)
 assert np.array_equal(n.to_numpy(),z['tick'])
 plans=f[f.market==m];ds=sorted(plans.date.unique())
 times=np.arange(d.get_loc(ds[0]),d.searchsorted('2026-11-01'))
 counts={k:[] for k in H+[0]}
 for start,end in zip(ds,ds[1:]+['2026-11-01']):
    a=np.arange(d.get_loc(start),d.searchsorted(end))
    b=n.get_indexer(plans[plans.date==start].ticker)
    if start>='2024':
        u=(dates>=start)&(dates<end)
        assert np.array_equal(i[u],np.repeat(a,len(b))) and np.array_equal(j[u],np.tile(b,len(a)))
    cur=o[np.ix_(a,b)];ok=np.isfinite(cur)&(cur>0)
    for h in range(1,21):
        l=a+h-1
        close=c[np.ix_(np.minimum(l,len(d)-1),b)]
        vol=v[np.ix_(np.minimum(l,len(d)-1),b)]
        ok&=(l[:,None]<len(d))&np.isfinite(close)&(close>0)&(vol>0)&np.isfinite(vol)
        if h in H:counts[h].extend(ok.sum(1))
        if h==5:counts[0].extend([ok[0].sum()]+[0]*(len(a)-1))
 for k in H+[0]:
    h=k or 5
    log=train[(train.m==m)&(train.model==k)]
    assert len(log)==34 and log.ntrain.is_monotonic_increasing
    assert np.array_equal(log.ntrain,[np.sum(np.array(counts[k])[times+h-1<d.get_loc(dt)]) for dt in log.date])
 for jj,h in enumerate(H):
    y=np.log1p(z['R'][:,:h].astype(float)).mean(1)
    assert np.allclose(y,z['y'][:,jj],atol=2e-7,equal_nan=True)
 assert not (np.diff(np.isfinite(z['R']).astype(int),axis=1)>0).any()
 print(m,'OK',len(i))
