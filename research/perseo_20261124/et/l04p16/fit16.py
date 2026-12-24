import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
import pandas as pd,numpy as np
from pathlib import Path
w=Path('p16');old=Path('p14')
blocks={'ret':['m1','m5','m10','m20'],'vol':['mvol'],'breadth':['mb5','mb20']}
cols=sum(blocks.values(),[])
variants={'full':cols,**blocks,**{'no_'+k:[x for x in cols if x not in v] for k,v in {**blocks,**{c:[c] for c in cols}}.items()}}
pen=np.array([.01,.1,1,10])
records=[];audit=[]
def predict(d,area,ix,calendar):
 d=d.reset_index(drop=True);t=d.t.values;y=d.M2.values;month=d.date.str[:7].values
 assert (np.diff(t)>0).all() and (d.fit_end<d.t).all()
 med=d.mvol.expanding().median().shift().values
 for model,features in variants.items():
  if calendar!='W' and model!='full': continue
  X=d[features].values;F=np.full((len(d),5),np.nan)
  for m in np.unique(month[month>='2022']):
   test=month==m;cut=t[test].min();tr=(t+2<cut)&np.isfinite(y);n=tr.sum()
   assert n>=30
   mu=X[tr].mean(0);sd=X[tr].std(0).clip(1e-8);U=(X[tr]-mu)/sd;Q=(X[test]-mu)/sd
   avg=y[tr].mean();B=np.linalg.solve((U.T@U)[None,:,:]+(n*pen)[:,None,None]*np.eye(U.shape[1]),np.broadcast_to(U.T@(y[tr]-avg),(4,U.shape[1]))[:,:,None])[:,:,0]
   F[test,:4]=avg+Q@B.T;F[test,4]=avg
   if m<'2024': continue
   valid=tr&np.isfinite(F[:,0]);j=np.mean((F[valid,:4]-y[valid,None])**2,axis=0).argmin()
   valid&=y!=0
   assert max(t[valid])+2<cut and max(t[tr])+2<cut
   audit.append([area,ix,calendar,model,m,n,valid.sum(),cut,max(t[tr])+2,max(t[valid])+2,pen[j]])
   freq=(y[tr&(y!=0)]>0).mean()
   for i in np.flatnonzero(test):
    def cal(k):return (y[valid]-F[valid,k]+F[i,k]>0).mean()
    records.append([area,ix,calendar,model,d.date[i],t[i],y[i],F[i,j],cal(j),cal(4),freq,int(d.mvol[i]>med[i]),int(d.mb5[i]>.5),pen[j]])
for a in ['TR','USA','EU']:
 daily=pd.read_csv(w/(a+'_daily.csv.gz'));weekly=pd.read_csv(old/(a+'_market.csv.gz'))
 for ix in ['all','ex']:
  u=weekly[weekly['index']==ix];v=daily[daily['index']==ix]
  check=cols+['M2','nf','n']
  assert np.allclose(u[check],v.set_index('date').loc[u.date,check],equal_nan=True,rtol=0,atol=1.e-12)
  predict(u,a,ix,'W')
  for k in range(5):predict(v[pd.to_datetime(v.date).dt.weekday==k],a,ix,str(k))
out=pd.DataFrame(records,columns='area ix cal model date t M f p p0 freq high wide penalty'.split())
for a in out.area.unique():
 z=pd.read_csv(old/(a+'_market_locked.csv.gz')).rename(columns={'index':'ix'}).query('h==2')
 s=out.query("area==@a and cal=='W' and model=='full'").merge(z,on=['date','ix'],validate='1:1')
 assert len(s)==len(z) and np.allclose(s[['M_x','f','p','p0']],s[['M_y','fM','pM','pM0']],rtol=0,atol=1e-11,equal_nan=True)
 print(a,len(s),'P14 matched')
out.to_csv(w/'locked.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.16g')
pd.DataFrame(audit,columns='area ix cal model month ntrain nval cut last_train last_val penalty'.split()).to_csv(w/'audit.csv',index=False)
