import pandas as pd,numpy as np
from scipy.special import expit,logit
from pathlib import Path
D=Path('et158')
assert (D/'coverage.csv').read_bytes()==Path('et157/coverage.csv').read_bytes()
metrics=pd.read_csv(D/'metrics.csv')
old=pd.read_csv('et157/metrics.csv')
cols=['m','model','scope']
pd.testing.assert_frame_equal(metrics[metrics.model.isin(['freq','half','ET151'])][old.columns].set_index(cols).sort_index(),old[old.model.isin(['freq','half','ET151'])].set_index(cols).sort_index())
tr=pd.read_csv(D/'train.csv')
pr=pd.read_csv('et157/train.csv')
assert len(tr)==102 and (tr.n==pr.complete_mature).all() and (tr.date==pr.date).all() and (tr['last']<tr.date).all()
for m,u in tr.groupby('m'):
    assert len(u)==34 and u.n.is_monotonic_increasing
    z=dict(np.load(D/(m+'.npz')))
    days=z['day'][z['t']].astype('U7')
    v=z['valid'];p=z['p']
    assert np.all(p[~v]==p[~v,:1])
    for r in u.itertuples():
        w=p[(days==r.month)&v]
        x=logit(w[:,1].clip(1e-6,1-1e-6))
        assert np.allclose(w[:,2],expit(r.shift+x)) and np.allclose(w[:,3],expit(r.intercept+r.slope*x))
    print(m,'slope min max last neg',u.slope.min(),u.slope.max(),u.slope.iloc[-1],sum(u.slope<0))
    w=metrics.query('m==@m').pivot(index='scope',columns='model',values='brier')
    print((w[['C']].values-w[['ET151','freq','half']]).round(5))
