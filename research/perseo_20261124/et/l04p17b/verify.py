from fit import *
from math import ceil
months=pd.period_range('2024-01','2026-10',freq='M').astype(str)
checks=[];rows=[]
data=read(w/'details.csv.gz');ext=read(w/'extra_locked.csv.gz')
for a in areas:
 orig=read('p17/'+a+'_data.csv.gz')
 z=np.load('pannelli/'+a+'.npz');c=z['close'];o=z['open'];v=z['volume']
 for ix in ['all','ex']:
  s=data[(data.area==a)&(data['index']==ix)].reset_index(drop=True)
  u=ext[(ext.area==a)&(ext['index']==ix)].reset_index(drop=True)
  assert s.date.equals(u.date)
  q=orig[(orig['index']==ix)&orig.date.isin(s.date)]
  yy=[]
  for row in q.itertuples():
   i=np.fromstring(row.members,dtype=int,sep=';');f=np.fromstring(row.fam,dtype=int,sep=';')
   t=row.t;ok=(o[t+1,i]>0)&(c[t+1:t+3,i]>0).all(0)&(v[t+1:t+3,i]>0).all(0)
   wt=1/np.bincount(f)[f];assert wt[ok].sum()>=wt.sum()*.8
   yy.append(np.average(np.log(c[t+2,i[ok]]/o[t+1,i[ok]]),weights=wt[ok]))
  err=np.abs(yy-s.M2).max();assert err<1e-12
  checks.append([a,ix,err,len(q),s.date.min(),s.date.max()])
  low=s.weak.values==1;high=s.highdisp.values==1;y=(s.M2.values>0).astype(float)
  def gain(k,l):return (u[k].values-y)**2-(u[l].values-y)**2
  M=(s.date.str[:7].values[:,None]==months.to_numpy()[None,:]).astype(float).T
  for L in [3,6]:
   rng=np.random.default_rng(17020+L)
   b=((rng.integers(0,34,(10000,ceil(34/L),1))+np.arange(L))%34).reshape(10000,-1)[:,:34]
   def dist(x,flag):
    count=(M@flag)[b].sum(1);total=(M@(flag*x))[b].sum(1)
    return total/np.where(count==0,np.nan,count)
   for label,x in [('sector_lag',s.lagSpread.values*100),('market',s.M2.values*100),('W_to_R_allweeks',gain('W','unconditionalR')),('WR_to_R_allweeks',gain('WR','unconditionalR')),('flag_to_negative',gain('flag','negative5')),('W_to_dd',gain('W','dd')),('W_to_shock',gain('W','shock')),('W_to_flag',gain('W','flag')),('W_to_matched_WR',gain('W','WR_at_W'))]:
    flag=low&high if label in ['sector_lag','market'] else low
    delta=dist(x,flag);avg=x[flag].mean()
    if label in ['sector_lag','market']:
     delta-=dist(x,low&~high);avg-=x[low&~high].mean()
    rows.append([a,ix,L,label,avg,*np.nanquantile(delta,[.025,.975]),np.isfinite(delta).sum()])
pd.DataFrame(checks,columns='area ix M2_error n first last'.split()).to_csv(w/'reconstruction.csv',index=False)
pd.DataFrame(rows,columns='area ix L contrast gain lo95 hi95 valid'.split()).to_csv(w/'explore.csv',index=False)
