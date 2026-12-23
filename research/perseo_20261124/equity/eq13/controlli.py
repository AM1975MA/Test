from pathlib import Path
import numpy as np,pandas as pd
R=Path('eq13')
T=Path('tmp12')
days=pd.DatetimeIndex(np.load(T/'prices_TR.npz')['dates'])
z=dict(np.load(T/'C.npz'))
a=pd.read_csv(R/'omissioni.csv')
assert len(a)==23
for r in a.itertuples():
 v=np.load(T/(r.variante+'.npz'))
 k=days.get_loc(r.omessa)
 assert np.array_equal(np.setdiff1d(z['ix'],v['ix']),[k])
 for m in ['ids','w','mode','alert']:
  np.testing.assert_array_equal(v[m][0,1,:k],z[m][-1,1,:k])
for tag in 'AC':
 p=pd.read_csv(R/f'conti_{tag}.csv')
 for (variant,c),g in p.groupby(['variante','conto']):
  dd=np.load(T/('dd_'+variant+c+'.npy'))
  np.testing.assert_allclose(dd,g.dd,rtol=0,atol=1e-10)
a=pd.concat([pd.read_csv(R/('anomale_'+t+'.csv')) for t in 'AC'])
print(a[a.paniere==0][['variante','modello','cagr','dd','volume_zero','oltre_volume']])
assert len(a)==819
print('DD, sequenza temporale, saldi verificati')
