"""Incrocio degli orologi, del passaggio U109-M5 e degli stop simulati."""
import numpy as np,pandas as pd
from pathlib import Path
B=Path('W09');R=Path('rebuild');F=Path('orig/Perseo_F29/frozen')
u=pd.read_csv('W08/u75/segnali.csv.gz')
assert (u.known<u.date).all() and (u.local_known<u.date).all()
assert (u.latest_training_end.isna()|(u.latest_training_end<u.known)).all()
g=pd.read_csv('W07/integrazione.csv')
assert (g.noto<g.formazione).all() and (g.punteggio<g.formazione).all()
print('U75',len(u),u.latest_training_end.count(),'W07',len(g))
t=np.load(B/'ordini.npz')
ev=pd.read_pickle(R/'full/m5.pkl')
checks=[];diff=[];rows=[]
for m in ('TR','USA','EU'):
 p=pd.read_csv(B/(m+'_piani.csv'))
 q=pd.read_csv(F/'m5'/('plan_'+m+'.csv'))
 q=q[q.a.notna()&(q.date<'2026-11-02')].reset_index(drop=True)
 for c in ['a','b','known']:pd.testing.assert_series_equal(q[c],p[c+'_nuovo'],check_names=False)
 assert p.date.equals(q.date) and (p.known<p.date).all()
 days=pd.DatetimeIndex(np.load(F/'corrette'/(m+'.npz'))['dates']);ix=days.get_indexer(p.date)
 assert ix.min()>0
 z=pd.read_csv(R/(m+'F7.csv')).set_index('date').loc[p.date].reset_index()
 change=(z.a!=p.a)|(z.b!=p.b)
 bad=days[ix-1]!=pd.to_datetime(p.known)
 assert not (bad&change).any() and not ev[(ev.market==m)&ev.date.isin(pd.to_datetime(p.date[bad]))].shape[0]
 for i in p.index[bad]:diff.append([m,p.date[i],p.known[i],days[ix[i]-1],False])
 d=pd.read_csv(B/(m+'_tape.csv'));assert not d.iloc[:,4:-1].values.any()
 assert not pd.read_csv(B/(m+'_native.csv')).scarti.any()
 checks.append([m,len(p),sum(p.date<='2024-06-14'),sum(bad),sum(change),len(u[u.market==m]),u[u.market==m].latest_training_end.count()])
 gr=np.load(R/('grid_'+m+'d2.npz'));dates=pd.DatetimeIndex(gr['dates'])
 op,low,pc,dist,obs=[gr[k] for k in ('O','L','PC','dist','observed')]
 for model in ['E0414','S11']:
  for lag,sc in enumerate(['base','lag']):
   f=t[m+'_'+model+'_'+sc];stop=f[f['stop']==1];i=stop['day'].astype(int);j=stop['id'].astype(int)
   assert min(i)>=lag
   trigger=pc[i,j]*(1-dist[i-lag,j])
   assert obs[i,j].all() and ((op[i,j]<=trigger)|(low[i,j]<=trigger)).all()
   np.testing.assert_array_equal(stop['price'],np.minimum(op[i,j],trigger))
   bought={(o['day'],o['id']) for o in f if o['qty']>0}
   new=np.array([(o['day'],o['id']) in bought for o in stop])
   rows.append([m,model,sc,len(stop),sum(op[i,j]<=trigger),sum(new),sum(new&(op[i,j]<=trigger))])
pd.DataFrame(checks,columns='area coppie prefisso disallineamenti_M5 sostituzioni_F7 U75 date_fine_train'.split()).to_csv(B/'raccordo.csv',index=False)
pd.DataFrame(diff,columns='area formazione noto precedente_locale sostituzione'.split()).to_csv(B/'calendario.csv',index=False)
pd.DataFrame(rows,columns='area modello scenario stop gap acquisto_stesso_giorno acquisto_gia_sotto'.split()).to_csv(B/'stop.csv',index=False)
print(checks,rows)
