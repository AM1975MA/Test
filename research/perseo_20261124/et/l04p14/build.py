import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
import numpy as np,pandas as pd
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
from pathlib import Path
import sys
root=Path('p14')
H=[1,2,5,10,20]
areas=['TR','USA','EU']
def write(df,name):
 df.to_csv(root/(name+'.csv.gz'),index=False,compression={'method':'gzip','mtime':0},float_format='%.16g')
def fw(fam):
 _,inv,k=np.unique(fam,return_inverse=True,return_counts=True)
 return (1/k[inv])/len(k)
def build(area):
 a=dict(np.load('pannelli/'+area+'.npz')); dates=pd.DatetimeIndex(a['dates']); n=len(dates)
 c,o,v=a['close'],a['open'],a['volume']
 good=np.isfinite(c)&(c>0)&np.isfinite(v)&(v>0)
 with np.errstate(divide='ignore',invalid='ignore'):
  r=np.vstack([np.full(c.shape[1],np.nan),np.diff(np.log(np.where(good,c,np.nan)),axis=0)])
 r[np.abs(r)>.35]=np.nan
 iso=dates.isocalendar(); week=iso.year.astype(str)+'-'+iso.week.astype(str); weekly=np.flatnonzero(np.r_[week.to_numpy()[1:]!=week.to_numpy()[:-1],True])
 months=dates.to_period('M').astype(str).to_numpy(); groups=[]; last=''; rows=[]; markets=[];cov=[]
 for t in weekly:
  if dates[t].year<2020 or t<252 or t+1>=n: continue
  if months[t]!=last:
   d=np.flatnonzero(months==months[t])[0]; last=months[t];groups=[]
   if d<252:continue
   past=r[d-126:d]; ids=np.flatnonzero(np.isfinite(past).sum(0)>=110)
   x=past[:,ids]; mu=np.nanmean(x,axis=0); X=np.nan_to_num(x-mu); norms=np.linalg.norm(X,axis=0)
   ids=ids[norms>1e-8]; X=X[:,norms>1e-8]; X/=np.linalg.norm(X,axis=0)
   if len(ids)<4: continue
   corr=np.clip(X.T@X,-1,1); np.fill_diagonal(corr,1)
   tree=linkage(squareform(1-corr,checks=False),method='complete')
   broad=fcluster(tree,.20,criterion='distance'); fam=fcluster(tree,.005,criterion='distance')
   excluded=np.zeros(len(ids),bool)
   for g in np.unique(broad):
    ix=np.flatnonzero(broad==g)
    if len(np.unique(fam[ix]))>=4:groups.append(ix);excluded[ix]=True
  if not groups: continue
  day=str(dates[t].date()); base=dict(area=area,date=day,t=t,fit_end=d-1)
  valid=np.isfinite(r[t-29:t+1,ids]).all(0)
  outcomes={}
  for h in H:
   y=np.full(c.shape[1],np.nan)
   if t+h<n:
    ok=good[t+1:t+h+1].all(0)&np.isfinite(o[t+1])&(o[t+1]>0)
    y[ok]=np.log(c[t+h,ok]/o[t+1,ok])
   outcomes[h]=y
  for index,mask in [('all',valid),('ex',valid&~excluded)]:
   mi=ids[mask]; mf=fam[mask];mw=fw(mf)
   if len(mi)==0: continue
   past=r[t-19:t+1,mi];mp=past@mw
   m=dict(**base,index=index,n=len(mi),nf=len(np.unique(mf)),members=';'.join(map(str,mi)),fam=';'.join(map(str,mf)))
   for k in [1,5,10,20]:m['m'+str(k)]=mp[-k:].sum()
   m['mvol']=mp.std()
   for k in [5,20]:m['mb'+str(k)]=(past[-k:].sum(0)>0)@mw
   for h,y in outcomes.items():
    finite=np.isfinite(y[mi]);mass=mw[finite].sum()
    m['mass'+str(h)]=mass
    m['M'+str(h)]=y[mi[finite]]@mw[finite]/mass if mass>=.8-1e-12 else np.nan
   markets.append(m);count=0;covered=0
   for g,group in enumerate(groups):
    ix=group[valid[group]];ci=ids[ix];cf=fam[ix]; nf=len(np.unique(cf))
    if nf<4:continue
    if index=='ex':assert not np.intersect1d(mi,ci).size
    count+=1;covered+=len(ci)
    w=fw(cf);gp=r[t-19:t+1,ci];p=gp@w
    row=dict(**base,index=index,cluster=g,n=len(ci),nf=nf,members=';'.join(map(str,ci)),fam=';'.join(map(str,cf)))
    for k in [1,5,10,20]:row['r'+str(k)]=(p-mp)[-k:].sum()
    row['rvol']=(p-mp).std()
    row['disp']=np.sqrt(((gp.sum(0)-p.sum())**2)@w)
    row['size']=np.log(nf)
    for k in [5,20]:row['rb'+str(k)]=(gp[-k:].sum(0)>0)@w-m['mb'+str(k)]
    for h,y in outcomes.items(): row['Y'+str(h)]=y[ci]@w
    rows.append(row)
   cov.append(dict(**base,index=index,eligible=len(ids),market_lines=len(mi),market_families=m['nf'],clusters=count,covered=covered))
 write(pd.DataFrame(rows),area+'_samples');write(pd.DataFrame(markets),area+'_market')
 pd.DataFrame(cov).to_csv(root/(area+'_coverage.csv'),index=False)
 print(area,len(rows),len(markets))
if __name__=='__main__':build(sys.argv[1])
