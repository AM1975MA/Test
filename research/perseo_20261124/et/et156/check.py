from pathlib import Path
import pandas as pd,numpy as np
D=Path('et156')
def read(k):return pd.read_csv(D/(k+'.csv'),float_precision='round_trip')
a=read('audit');v=pd.read_csv(D/'pred.csv.gz',float_precision='round_trip')
c=read('calibration')
assert (a.eligible==a.unique).all() and a.eligible.sum()==58030
assert (a.prior<a.date).all() and (c['last']<c.date).all() and (c.slope>=0).all()
assert (v['last']<v.date).all() and not v.duplicated(['m','date','ticker']).any()
for m,g in a.groupby('m'):
    assert g.mature.is_monotonic_increasing
    b=pd.read_csv('et154/universe.csv').query("m==@m").dropna(subset=['ret'])
    for row in g.itertuples():assert (b.end<row.date).sum()==row.mature
    w=v[v.m==m]
    for s,k in [('all',w.R>0),('R50',w.R<=50),('R20',w.R<=20),('R10',w.R<=10),('UNICA',w.weight.notna())]:
        t=w[k&w.ret.notna()]
        z=c[(c.m==m)&(c.scope==s)]
        for row in z.itertuples():assert (t.end<row.date).sum()==row.n
q=read('scores');p=read('pairs');t=read('holders')
base=pd.read_csv('direzione155/summary.csv')
for k,h in [('Z','z'),('P','pct'),('freq','freq')]:
    b=q[(q.target=='A')&(q.model==k)].merge(base[base.model==h],on=['m','scope'])
    assert len(b)==9 and np.allclose(b.brier_x,b.brier_y) and np.allclose(b.auc_x,b.auc_y)
x=pd.read_csv(D/'scores.csv.gz',float_precision='round_trip').dropna(subset=['ret'])
for (m,s,d),z in x[(x.target=='A')&x.scope.isin(['UNICA','R10'])].groupby(['m','scope','date']):
    i,j=np.triu_indices(len(z),1);r=z.ret.values;u=z.P.values
    test=np.sign(r[i]-r[j])*np.sign(u[j]-u[i]);test=test[r[i]!=r[j]]
    if len(test):
        if 'y' not in globals():y=read('comparisons').query("model=='AP'").set_index(['m','scope','date'])
        assert np.isclose(y.loc[(m,s,d),'correct'],.5+.5*test.mean())
print('OK',len(v),len(c),len(q),len(p))
