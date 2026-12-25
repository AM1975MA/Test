"""Verifica indipendente dei fit con minimi quadrati aumentati e prefissi fisici delle matrici."""
from annidato import feature,rank,grid,R
import numpy as np,pandas as pd
from scipy.stats import spearmanr
S=pd.read_csv(R/'segnali.csv');F=pd.read_csv(R/'fold.csv').dropna();res=[]
for m in ['TR','USA','EU']:
 z=np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz');d=pd.DatetimeIndex(z['dates']);x=np.log(z['close'])
 hist=[];inner=[];valid=[];checks=[]
 for j in np.flatnonzero(~d.to_period('M').duplicated())+1:
  if d[j].year<2020:continue
  if d[j]>=pd.Timestamp('2026-11-02'):break
  future=x[:j].copy() if m!='TR' else x[max(0,j-127):j].copy()
  ok,B,mom=feature(future[-127:])
  group=[t for t in hist if t[0]+21<=j-5]
  vs=[t for t in inner if t[0]+21<=j-5]
  preds=None
  if len(group)>=12:
   X=np.concatenate([t[1] for t in group]);y=np.concatenate([t[2] for t in group]);bs=[]
   for penalty in grid:
    b=np.linalg.lstsq(np.vstack([X,np.eye(9)*np.sqrt(penalty*len(group))]),np.r_[y,np.zeros(9)],rcond=None)[0];bs.append(b)
   preds=B@np.array(bs).T
  if len(vs)>=12:
   best=np.argmax(np.mean([t[1] for t in vs],0))
   date=str(d[j].date());f=F[(F.area==m)&(F.data==date)].iloc[0]
   assert f['lambda']==grid[best] and f.fit==len(group) and f.validazioni==len(vs)
   for lag in (0,10):
    k=j+lag
    allow,bd,v=feature(x[k-127:k].copy())
    scores=bd@bs[best];top=np.argsort(-np.where(allow,scores,-np.inf),kind='stable')[:2]
    pair=S.query('area==@m and tipo=="N" and data==@date and offset==0') if lag==0 else S[(S.area==m)&(S.tipo=='N')&(S.data==str(d[k].date()))]
    assert np.array_equal(pair[['a','b']].values[0],top),(m,date)
    checks.append([m,date,lag,len(group),len(vs),grid[best],int(allow.sum()),d[k-1],d[k]])
  # A separate reference label store. Only rows with end <= j-5 are read at later fits.
  if d[j+21]>=pd.Timestamp('2026-11-02'):continue
  z1=x[j+21]-x[j];keep=ok&np.isfinite(z1)
  if keep.sum()<=10:continue
  Y=rank(z1[keep]);V=B[keep];hist.append([j,(V-V.mean(0))/np.sqrt(len(V)),Y/np.sqrt(len(V))])
  if preds is not None:inner.append([j,[spearmanr(Y,r[keep]).statistic for r in preds.T]])
 res.extend(checks);print(m,len(checks),flush=True)
pd.DataFrame(res,columns='area piano ritardo stima validazioni penalita titoli noto data'.split()).to_csv(R/'verifica_ridge.csv',index=False)
