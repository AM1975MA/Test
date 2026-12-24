import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
from pathlib import Path
import numpy as np,pandas as pd,sys
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
root=Path('p15m')
areas=['TR','USA','EU']
def write(df,name):
 df.to_csv(root/(name+'.csv.gz'),index=False,compression={'method':'gzip','mtime':0},float_format='%.17g')
def fw(fam):
 _,inv,k=np.unique(fam,return_inverse=True,return_counts=True)
 return (1/k[inv])/len(k)
def get(area):
 a=dict(np.load('pannelli/'+area+'.npz')); dates=pd.DatetimeIndex(a['dates'])
 c,o,v=a['close'],a['open'],a['volume']
 good=np.isfinite(c)&(c>0)&np.isfinite(v)&(v>0)
 r=np.vstack([np.full(c.shape[1],np.nan),np.diff(np.log(np.where(good,c,np.nan)),axis=0)])
 r[np.abs(r)>.35]=np.nan
 return a,dates,c,o,good,r
def daily(area):
 a,dates,c,o,good,r=get(area)
 months=dates.to_period('M').astype(str).to_numpy();rows=[]
 iso=dates.isocalendar();week=iso.year.astype(str)+'-'+iso.week.astype(str)
 for mo in np.unique(months[(months>='2020-01')&(months<='2026-10')]):
  ts=np.flatnonzero(months==mo);d=ts[0]
  if d<252:continue
  past=r[d-126:d]; ids=np.flatnonzero(np.isfinite(past).sum(0)>=110)
  x=past[:,ids];X=np.nan_to_num(x-np.nanmean(x,axis=0)); norms=np.linalg.norm(X,axis=0)
  ids=ids[norms>1e-8]; X=X[:,norms>1e-8]; X/=np.linalg.norm(X,axis=0)
  corr=np.clip(X.T@X,-1,1); np.fill_diagonal(corr,1)
  tree=linkage(squareform(1-corr,checks=False),method='complete')
  broad=fcluster(tree,.20,criterion='distance'); fam=fcluster(tree,.005,criterion='distance')
  excluded=np.zeros(len(ids),bool)
  for g in np.unique(broad):
   ix=np.flatnonzero(broad==g)
   if len(np.unique(fam[ix]))>=4:excluded[ix]=True
  assert excluded.any()
  for t in ts:
   valid=np.isfinite(r[t-29:t+1,ids]).all(0)
   y=np.full(c.shape[1],np.nan)
   if t+2<len(dates):
    ok=good[t+1:t+3].all(0)&np.isfinite(o[t+1])&(o[t+1]>0)
    y[ok]=np.log(c[t+2,ok]/o[t+1,ok])
   for index,mask in [('all',valid),('ex',valid&~excluded)]:
    mi=ids[mask]; mf=fam[mask];mw=fw(mf)
    assert len(mi)>0
    past=r[t-19:t+1,mi];mp=past@mw
    m=dict(area=area,date=str(dates[t].date()),t=t,fit_end=d-1,day=dates[t].weekday(),weekly=int(week.iloc[t]!=week.iloc[t+1]),index=index,n=len(mi),nf=len(np.unique(mf)),members=';'.join(map(str,mi)),fam=';'.join(map(str,mf)))
    for k in [1,5,10,20]:m['m'+str(k)]=mp[-k:].sum()
    m['mvol']=mp.std()
    for k in [5,20]:m['mb'+str(k)]=(past[-k:].sum(0)>0)@mw
    finite=np.isfinite(y[mi]);mass=mw[finite].sum()
    m['mass2']=mass
    m['M2']=y[mi[finite]]@mw[finite]/mass if mass>=.8-1e-12 else np.nan
    rows.append(m)
 d=pd.DataFrame(rows);ref=pd.read_csv('p14/'+area+'_market.csv.gz');sub=d[d.weekly==1]
 for k in ['date','index','members','fam']:assert np.array_equal(sub[k].values,ref[k].values),k
 for k in 'm1 m5 m10 m20 mvol mb5 mb20 M2'.split():assert np.allclose(sub[k],ref[k],atol=1e-13,rtol=0,equal_nan=True),k
 write(d,area+'_data');print(area,len(d),len(sub))
if __name__=='__main__':daily(sys.argv[1])
