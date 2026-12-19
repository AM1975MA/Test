import pandas as pd,numpy as np
from pathlib import Path
D=Path('et157')
metrics=pd.read_csv(D/'metrics.csv')
old=pd.read_csv('et151/direction.csv').query("year=='all' and scope=='all' and model=='full'").set_index('market')
for m,ref in old.iterrows():
    z=dict(np.load(D/(m+'.npz')))
    d=dict(np.load('et148/'+m+'_daily.npz'))
    g=np.load('et149/'+m+'_panel.npz')['gain']
    day=d['day'];elig=d['fam']>=0
    a,b=np.nonzero(elig&((day>='2024')&(day<'2026-11'))[:,None])
    assert np.array_equal(a,z['t']) and np.array_equal(b,z['j'])
    assert np.array_equal(z['g'],g[a,b],equal_nan=True)
    assert np.array_equal(d['valid'][a,b],z['valid'])
    assert np.isfinite(z['p']).all()
    good=z['valid'];obs=np.isfinite(z['g'])
    assert (good&obs).sum()==ref.n
    row=metrics.query("m==@m and scope=='complete' and model=='ET151'").iloc[0]
    assert row.n==ref.extreme and round(row.n*row.up)==ref.rising
    for k in ['BA','sensitivity','specificity','accuracy']:assert abs(row[k]-ref[k])<1e-8
    tr=pd.read_csv(D/'train.csv').query('m==@m')
    assert len(tr)==34 and tr.complete_mature.is_monotonic_increasing
    hist=elig&(abs(g)>=.04)
    for r in tr.itertuples():
        t=np.searchsorted(day,r.month)
        x=hist[:t-5]
        assert x.sum()==r.all_mature and (x&d['valid'][:t-5]).sum()==r.complete_mature
        assert (g[:t-5][x]>0).sum()==r.positive and r.last<r.date
        ids=day[a].astype('U7')==r.month
        assert ids.sum()==r.test and (ids&good).sum()==r.valid
        assert np.allclose(z['p'][ids&~good],(1+r.positive)/(2+r.all_mature))
    w=metrics.query("m==@m").pivot(index='scope',columns='model',values='brier')
    print(m,'J-freq', (w.J-w.freq).round(5).to_dict())
print('OK')
