"""Coerenza su file di risultato, senza importare il motore delle strategie."""
from pathlib import Path
import numpy as np,pandas as pd
O=Path('eq02/out');T=Path('tmp02');d=pd.DatetimeIndex(np.load('tmpstock/prezzi.npz')['dates'])
first=d.get_loc('2024-01-02')
m=np.flatnonzero(~d.to_period("M").duplicated()&(d.year>=2024))
x=pd.read_csv(O/'sintesi.csv')
assert len(x)==48 and not x.duplicated(['config','scenario','strategia']).any()
allrows=[]
for tag in 'ABC':
 a=np.load(T/tag/'conti.npz');p=np.load(T/tag/'pesi.npz');z=pd.read_csv(O/tag/'conti.csv')
 rc=a['nav'][...,m[1:]]/a['nav'][...,m[:-1]]-1.
 mu=rc.mean(-1)
 y=mu/rc.std(-1,ddof=1)*np.sqrt(12)
 s=mu/np.sqrt((np.minimum(0,rc)**2).mean(-1))*np.sqrt(12)
 np.testing.assert_allclose(z.sharpe,y.ravel())
 np.testing.assert_allclose(z.sortino,s.ravel())
 np.testing.assert_allclose(z.finale,a['nav'][...,-1].ravel())
 assert not p['w'][:,:,:m[0]+1].any() and not p['alert'][:,:,:m[0]+1].any()
 for row in x[x.config==tag].itertuples():
  sub=z.query('scenario==@row.scenario and strategia==@row.strategia')
  assert abs(sub.iloc[0].cagr-row.cagr)<1e-10
  assert abs(sub.iloc[1:].cagr.median()-row.mediana)<1e-10
  assert abs((1+row.r2024)*(1+row.r2025)*(1+row.r2026)-row.finale/1e4)<1e-8
 if tag=='A':continue
 t=pd.read_csv(O/f'o7_{tag}.csv')
 assert (pd.to_datetime(t.ultimo)<pd.to_datetime(t.mese+'-01')).all()
 h=np.load(T/f'o7_{tag}.npz');ks=h['ks'];ids=h['ids']
 for i,k in enumerate(ks):
  month=str(d[k].to_period('M'))
  assert abs(t.loc[t.mese==month,'soglia'].item()-h['thr'][i])<1e-10
  scores=h['pred'][:,i]
  act=(scores.max(-1)>h['thr'][i])&(scores[:,0]!=scores[:,1])
  expected=ids[np.arange(len(ids)),i,scores.argmax(-1)]+1
  np.testing.assert_array_equal(np.where(act,expected,0),p['alert'][:,2,k])
 t=pd.read_csv(O/f'din_{tag}.csv')
 assert (pd.to_datetime(t.ultimoEsito)<pd.to_datetime(t.trimestre+'-01')).all()
 allrows.append(dict(tag=tag,n_din=len(t),test_o7=len(ids)*len(ks)))
for name,z1,z2 in [('u94_C','ultimo','piano'),('teste_C','ultimo','piano'),('f7_C','last_m6','known'),('f7_C','last_m45','known')]:
 a=pd.read_csv(O/(name+'.csv'));assert (a[z1]<a[z2]).all()
t=pd.read_csv(O/'freno.csv')
assert (pd.to_datetime(t.ultimo_esito)<pd.to_datetime(t.mese+'-01')).all()
assert pd.read_csv(O/'verifiche.csv').conti.sum()==1008
print('1008 conti, 48 confronti, verifiche temporali e O_7',allrows)
