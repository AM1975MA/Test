import pandas as pd,numpy as np
from pathlib import Path
from scipy.special import softmax
from scipy.optimize import minimize
s=Path('D2/et12/code/stima08.py').read_text()
exec(s[s.index('PRE='):s.index('def features')]+s[s.index('def fit('):s.index('def build(')])
P=Path('W06');log=[]
for m in ['TR','USA','EU']:
 t=pd.read_csv('tmp12/eventi'+m+'.csv',parse_dates=['date','fine'])
 z=np.load('tmp12/prices_'+m+'.npz');days=pd.DatetimeIndex(z['dates']);n=len(days)
 f=np.load(P/(m+'_fit.npz'));ix=f['I'];pp=f['pair'][:,0]
 first=pd.Series(days[np.repeat(ix,2)],index=pp.ravel()).groupby(level=0).min()
 t['ammesso']=t.id.map(first)
 a=np.load('tmp12/pre'+m+'.npz');X=a['X'];s=a['sigma'];alert=a['alert']
 dist=np.full((n,len(z['tickers'])),.055)
 for month in pd.date_range('2021-01-01','2026-10-01',freq='MS'):
  h=t[(t.fine<month)&(t.ammesso<month)&(t.date>='2020-01-01')]
  if h.date.nunique()<40 or h.y.nunique()!=3:continue
  assert (h.date<h.fine).all() and h.fine.max()<month and h.ammesso.max()<month
  w=1/h.groupby('date').date.transform('size').values
  pars=fit(h[PRE].values,h.y.values,w)
  j=days.to_period('M')==month.to_period('M')
  p=predict(X[j],*pars[:3]);sig=s[j]
  wide=~alert[j]&np.isfinite(sig)&(p[...,0]-p[...,2]<.1)
  dist[j,:-2]=np.where(wide,np.clip(sig*3,.055,.12),.055)
  log.append([m,month,len(h),h.date.nunique(),h.fine.max(),h.ammesso.max(),*pars[2].ravel()])
 np.save(P/(m+'_freno.npy'),dist)
pd.DataFrame(log).to_csv(P/'fit_stop.csv',index=False)
