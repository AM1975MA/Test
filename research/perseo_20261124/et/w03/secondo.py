"""Seconda soluzione a minimi quadrati aumentati e verifica del secondo titolo con correlazioni pandas."""
from ranking import feature,rank,percentile,lam,labels,R
import numpy as np,pandas as pd
rows=[]
for m in ['TR','USA','EU']:
 t=np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz');d=pd.DatetimeIndex(t['dates']);x=np.log(t['close'])
 ref=pd.read_csv(R/f'candidati_{m}.csv')
 seq=np.flatnonzero(~d.to_period('M').duplicated())+1
 seq=seq[(d[seq]>='2020-01-02')&(d[seq]<'2026-11-02')]
 groups=[];pending=[]
 for h in seq:
  while pending and pending[0]+21<=h-5:
   j=pending.pop(0)
   ok,B,_=feature(x[j-127:j]);y=x[j+21]-x[j];good=ok&np.isfinite(y)
   if good.sum()<=10:continue
   n=good.sum();u=B[good];r=percentile(y[good])**4
   groups.append(((u-u.mean(0))/np.sqrt(n),np.c_[rank(y[good]),(r-r.mean())/r.std()]/np.sqrt(n)))
  pending.append(h)
  if len(groups)<12:continue
  X=np.vstack([i for i,_ in groups]);Y=np.vstack([i for _,i in groups]+[np.zeros((9,2))])
  ok,B,_=feature(x[h-127:h].copy())
  pairs={}
  for k,key in zip(lam,['10','01','100']):
   coef=np.linalg.lstsq(np.vstack([X,np.eye(9)*np.sqrt(k*len(groups))]),Y,rcond=None)[0]
   for model,score in zip(['R','Q'],(B@coef).T):
    ids=pd.Series(score).where(ok).nlargest(10).index.to_list()
    rho=pd.DataFrame(x[h-64:h,ids]).diff().corr(min_periods=45).iloc[0].to_numpy()
    idx=next((i for i in range(1,len(ids)) if rho[i]<.8),1)
    pairs[model+key+'L']=ids[:2]
    pairs[model+key+'C']=[ids[0],ids[idx]]
  date=str(d[h].date())
  expected=ref[ref.data==date].set_index('id').loc[labels,['a','b']].values
  assert np.array_equal(expected,[pairs[key] for key in labels]),(m,date)
  rows.append([m,date,len(groups),len(expected),0])
 print(m,len(ref),flush=True)
pd.DataFrame(rows,columns='area data gruppi coppie scarti'.split()).to_csv(R/'secondo.csv',index=False)
