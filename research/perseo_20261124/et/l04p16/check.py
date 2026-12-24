import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import pandas as pd,numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
w=Path('p16');old=Path('p14')
z=pd.read_csv(w/'locked.csv.gz')
m=pd.read_csv(w/'metrics.csv');b=pd.read_csv(w/'bands.csv')
audit=pd.read_csv(w/'audit.csv')
assert (audit.last_train<audit.cut).all() and (audit.last_val<audit.cut).all()
assert not z.duplicated(['area','ix','cal','model','date']).any()
def ba(y,p): return ((p[y>0]>=.5).mean()+(p[y<0]<.5).mean())/2
ties=[];other=[];tests=[];checks=[]
p14=pd.read_csv(old/'basket.csv')
ro=pd.read_csv(w/'baskets.csv')
for a in ['TR','USA','EU']:
 d=pd.read_csv(w/(a+'_daily.csv.gz'));p=pd.read_csv(old/(a+'_market_locked.csv.gz'))
 for ix in ['all','ex']:
  g=z[(z.area==a)&(z.ix==ix)&(z.model=='full')];wk=g[g.cal=='W'].set_index('date')
  d0=p[(p['index']==ix)&(p.h==2)].set_index('date')
  assert np.allclose(wk.p,d0.pM,rtol=0,atol=1e-12)
  t=wk.M.notna()&(wk.M!=0);u=wk[t];v=d0[t]
  diff=u.p!=.5
  ties.append([a,ix,len(u),sum(~diff),sum((u.p<.5)!=(v.pM<.5)),ba(v.M,v.pM),ba(u.M,u.p),ba(u.M[diff],u.p[diff])])
  cnt=0
  for k in range(5):
   h=d[(d['index']==ix)&(pd.to_datetime(d.date).dt.weekday==k)].copy()
   X=h['m1 m5 m10 m20 mvol mb5 mb20'.split()].values
   y=h.M2.values;t=h.t.values;month=h.date.str[:7].values;F=np.full((len(y),4),np.nan)
   locked=g[g.cal==str(k)].set_index('t')
   for mo in sorted(set(month[month>='2022'])):
    test=month==mo;cut=t[test].min();train=(t+2<cut)&np.isfinite(y)
    sc=StandardScaler().fit(X[train])
    for j,pen in enumerate([.01,.1,1,10]):
     F[test,j]=Ridge(alpha=pen*train.sum(),solver='svd').fit(sc.transform(X[train]),y[train]).predict(sc.transform(X[test]))
    if mo<'2024':continue
    val=train&np.isfinite(F[:,0]);j=np.mean((F[val]-y[val,None])**2,axis=0).argmin()
    val&=y!=0
    prob=(np.sum((y[val]-F[val,j])[:,None]>-F[test,j],axis=0)/val.sum())
    assert np.allclose(locked.loc[t[test],'p'],prob,rtol=0,atol=1e-12)
    cnt+=test.sum()
   assert cnt>0
  checks.append([a,ix,cnt,len(wk)])
  for tag,sub in [('week',u),('fri_week',u[pd.to_datetime(u.index).weekday==4]),('fri_fit',g[(g.cal=='4')&g.M.notna()].set_index('date'))]:
   for bucket,ss in [('all',sub),('low',sub[sub.wide==0]),('high',sub[sub.wide==1])]:
    for yr,df in [('all',ss),*ss.groupby(ss.index.str[:4])]:
     if not len(df):continue
     Y=(df.M>0).astype(float);gain=(Y-df.freq)**2-(Y-df.p)**2
     other.append([a,ix,tag,bucket,yr,len(df),Y.mean(),ba(df.M,df.p),gain.mean(),gain.drop(gain.idxmax()).mean(),gain.idxmax(),sum(df.p==.5)])
 x=ro[(ro.area==a)&(ro['compare']=='D-S')];r=p14[(p14.area==a)&(p14.h==2)&(p14.comparison=='D-S')]
 assert np.allclose(x.gain,r.gain,atol=1e-12,rtol=0)
for k in ['freq-full','no_ret-full','no_vol-full','no_breadth-full','D-onlyM']:
 u=b[(b['compare']==k)&(b.ix=='all')];v=u[u.area=='TR']
 ok=[(v.lo>0).all(),(v[['omit24','omit25','omit26']].values>0).all(),(u[u.area=='USA'].gain>0).all(),(u[u.area=='EU'].gain>0).all(),(b[(b['compare']==k)&(b.ix=='ex')&(b.area=='TR')].gain>0).all()]
 if k=='D-onlyM':
  x=m[(m.area=='TR')&(m.ix=='all')&(m.scope=='group')].set_index('model')
  more=[x.at['onlyM','BA']>x.at['D','BA'],x.at['onlyM','down']>x.at['D','down'],x.at['onlyM','brier']<x.at['C','brier']]
 else:more=[None]*3
 tests.append([k,*ok,*more,all(ok) and (k!='D-onlyM' or all(more))])
for file,rows,cols in [('ties',ties,'area ix n ties switched original exact exclude'),('sensitivity',other,'area ix source breadth year n up BA gain omit_best best_date ties'),('gates',tests,'test bands years USA EU ex BA down C pass'),('checks',checks,'area ix refits weekly')]:
 pd.DataFrame(rows,columns=cols.split()).to_csv(w/(file+'.csv'),index=False)
