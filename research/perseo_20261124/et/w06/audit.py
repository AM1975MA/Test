from pathlib import Path
import pandas as pd,numpy as np,zipfile
P=Path('W06')
s=zipfile.ZipFile(next(Path('input/ETF').glob('*F7*zip'))).read('m6/m6.py').decode()
exec(s[s.index('LAMBDA='):s.index('ARMS=')]+s[s.index('def fit('):s.index('def choose(')])
r=Path('D2/inputs/Perseo_F29/frozen')
q=pd.read_csv(r/'m6/results/pair_forecasts.csv.gz',parse_dates=['date','end','known'])
assert (q.known<q.date).all()
f,c=fit(q)
for k in ['pr','pd']: np.testing.assert_allclose(f[k],q[k],rtol=0,atol=1.e-10,equal_nan=True)
assert (c.max_maturity<c.month+'-01').all()
c.to_csv(P/'m6.csv',index=False)
print(len(q),len(c))
g=pd.read_csv(r/'regenerated/calibration.csv')
assert (g.last_maturity.fillna('')<g.date.str[:7]+'-01').all()
b=pd.read_csv('D2/et12/results/D2_stima.csv')
assert (b.last_target<b.month).all() and (b.last_admission<b.month).all()
assert Path('D2/parametri.csv').read_bytes()==Path('D2/et12/results/D2_parametri.csv').read_bytes()
a=pd.read_csv(P/'graduatorie.csv');assert a.difformi.sum()==0
u=pd.read_csv('D2/et12/dati/piani.csv').query("date<'2026-11-02'").dropna(subset=['a'])
for m in ['TR','USA','EU']:
 t=pd.read_csv('tmp12/'+m+'_109.csv').query("date<'2026-11-02'")
 y=u[u.market==m].reset_index(drop=True)
 assert (y['known']<y.date).all()
 assert np.array_equal(t[['date','known','a','b']].values,y[['date','known','origin_a','origin_b']].values)
 print(m,len(y),y.changed.sum())
z=pd.read_csv(P/'replica.csv')
assert (z.CAGR-z.ricalcoloCAGR).abs().max()<1e-8 and (z.DD-z.ricalcoloDD).abs().max()<1e-8
print('Audit OK')
