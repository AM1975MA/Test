import pandas as pd,numpy as np
from pathlib import Path
D=Path('et159')
def read(p):return pd.read_csv(p,float_precision='round_trip')
t=read(D/'pred.csv.gz');q=read(D/'quality.csv')
w=t[t.date<'2026-10'].reset_index(drop=True)
p=read('area_mese/pred.csv.gz')
assert len(w)==36249 and w.A.count()==30955
assert not t.duplicated(['market','ticker','date']).any()
pd.testing.assert_frame_equal(w[p.columns[:-3]],p[p.columns[:-3]],check_exact=True)
assert np.allclose(p.pA,w.RA,atol=1e-12,rtol=0) and np.allclose(p.pF,w.RF,atol=1e-12,rtol=0)
assert np.allclose(t.RD,t.RA,atol=1e-12,rtol=0)
a=t.dropna(subset=['A'])
assert (a.G<=a.A+1e-12).all() and (a.L<=np.log1p(a.A)+1e-12).all() and np.allclose(a.P-a.N,a.A)
u=read(D/'train.csv')
assert len(u)==102 and (u['last']<u.date).all() and u.test.sum()==len(t)
for m,g in u.groupby('m'):
 assert len(g)==34 and g.ntrain.is_monotonic_increasing
 assert np.array_equal(g.ntrain.values[:-1],p[p.market==m].groupby('date').ntrain.first().values)
original=read('area_mese/comparison.csv')
c=read(D/'comparison.csv')
assert c.primary.sum()==9
for r in original.itertuples():
 x=c[(c.m==r.m)&(c.model=='RA')&(c.ref=='RF')&(c.metric==r.metric)]
 if r.metric=='corrF':continue
 assert len(x)==1 and abs(x.delta.iloc[0]-r.delta)<1e-8
cov=read(D/'coverage.csv')
for r in q.itertuples():
 assert r.TP+r.FP+r.TN+r.FN==cov[(cov.m==r.m)&(cov.window==r.window)].valid.iloc[0]
print('OK')
