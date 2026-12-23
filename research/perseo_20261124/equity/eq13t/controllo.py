"""Secondo calcolo dai percorsi giornalieri e dai piani, senza ordini nuovi."""
from pathlib import Path
import numpy as np,pandas as pd
T=Path('tmp12');R=Path('eq13t')
d=pd.read_csv(R/'conti.csv')
assert len(d)==240 and d.errore.max()<2e-6
assert not d.duplicated(['area','ramo','modello','scenario']).any()
for x in d.itertuples():
 a=np.load(T/f'{x.area}_{x.ramo}_{x.modello}_{x.scenario}.npz')
 v=a['nav'];dd=1-v/np.maximum.accumulate(v)
 assert len(a['ordini'])==x.ordini and np.isclose(dd.max(),x.dd,atol=1e-10)
 dt=(pd.Timestamp(x.fine)-pd.Timestamp(x.inizio)).days
 assert abs(np.expm1(np.log(v[-1]/v[0])*365.2425/dt)-x.cagr)<1e-10
for m in ['USA','EU','TR']:
 s={j:dict(np.load(T/f'{m}_{j}.npz')) for j in ('A','AM','CM','C')}
 assert np.array_equal(s['AM']['ix'],s['CM']['ix'])
 assert np.array_equal(s['AM']['pairs'],s['A']['pairs'])
 for j in ['A','AM','CM','C']:
  for k,key in enumerate(['classic','pairs']):
   a=s[j];assert np.array_equal(a['ids'][k][a['ix']],a[key])
 for k in ['pairs','classic']:
  if m!='TR':assert np.array_equal(s['C'][k],s['CM'][k])
 if m!='TR':
  for model in d.modello.unique():
   for sc in d.scenario.unique():
    v=[np.load(T/f'{m}_{j}_{model}_{sc}.npz')['nav'] for j in ['CM','C']]
    np.testing.assert_array_equal(*v)
print('Verificati calendari, coppie e 240 conti. Massimo errore di quadratura',d.errore.max())
