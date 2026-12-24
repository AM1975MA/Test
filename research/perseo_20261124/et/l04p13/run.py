import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
import numpy as np,pandas as pd
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
from pathlib import Path
from math import ceil
root=Path('p13')
H=[1,2,5,10,20]
def wmean(x,w,axis=-1): return np.sum(x*w,axis=axis)/np.sum(w)
def generate(area):
 a=dict(np.load('pannelli/'+area+'.npz')); dates=pd.DatetimeIndex(a['dates']); n=len(dates)
 c,o,v=a['close'],a['open'],a['volume']
 good=np.isfinite(c)&(c>0)&np.isfinite(v)&(v>0)
 with np.errstate(divide='ignore',invalid='ignore'):
  r=np.vstack([np.full(c.shape[1],np.nan),np.diff(np.log(np.where(good,c,np.nan)),axis=0)])
 r[np.abs(r)>.35]=np.nan
 rr=np.nan_to_num(r); rr2=rr**2
 iso=dates.isocalendar(); week=iso.year.astype(str)+'-'+iso.week.astype(str); weekly=np.flatnonzero(np.r_[week.to_numpy()[1:]!=week.to_numpy()[:-1],True])
 months=dates.to_period('M').astype(str).to_numpy(); groups=[]; last=''; rows=[]; cov=[]; ident=[]
 for t in weekly:
  if dates[t].year<2020 or t<252 or t+1>=n: continue
  if months[t]!=last:
   d=np.flatnonzero(months==months[t])[0]; last=months[t]
   if d<252:continue
   past=r[d-126:d]; ids=np.flatnonzero(np.isfinite(past).sum(0)>=110)
   x=past[:,ids]; mu=np.nanmean(x,axis=0); X=np.nan_to_num(x-mu); norms=np.linalg.norm(X,axis=0)
   ids=ids[norms>1e-8]; X=X[:,norms>1e-8]; X/=np.linalg.norm(X,axis=0)
   if len(ids)<4: continue
   corr=np.clip(X.T@X,-1,1); np.fill_diagonal(corr,1)
   tree=linkage(squareform(1-corr,checks=False),method='complete')
   broad=fcluster(tree,.20,criterion='distance'); fam=fcluster(tree,.005,criterion='distance')
   groups=[]
   for g in np.unique(broad):
    ix=np.flatnonzero(broad==g)
    if len(np.unique(fam[ix]))>=4:groups.append((ids[ix],fam[ix]))
   market_ids=ids; market_fam=fam;cache={}
  if not groups: continue
  num=0; observed=set(); qualified=0;eligible=0
  for g,(ids,fam) in enumerate(groups):
   full=ids.copy()
   # Complete recent trajectory, no missing observations in the last 30.
   valid=np.isfinite(r[t-29:t+1,ids]).all(0)
   ids=ids[valid]; fam=fam[valid]
   uf,inv,counts=np.unique(fam,return_inverse=True,return_counts=True)
   if len(uf)<4:continue
   w=1/counts[inv]; w/=w.sum()
   eligible+=1
   key=(g,tuple(ids))
   if key not in cache:
    mi=market_ids[~np.isin(market_ids,full)]
    mf=market_fam[~np.isin(market_ids,full)]
    _,im,ct=np.unique(mf,return_inverse=True,return_counts=True)
    mw=1/ct[im];mw/=mw.sum()
    # Month-start fixed market, no lines in the complete original cluster.
    ext=r[d-252:min(d+55,n),mi]
    market=np.nan_to_num(ext)@mw/(np.isfinite(ext)@mw).clip(1e-12)
    W=np.eye(len(uf))[inv]/counts
    x=r[d-252:d,ids];x=np.nan_to_num(x)@W/(np.isfinite(x)@W).clip(1e-12)
    x[(np.isfinite(r[d-252:d,ids])@W)==0]=np.nan
    bs=[estimate(x[i:i+126],market[i:i+126]) for i in [0,126]]
    fwd,rev=[np.array([b[j] for b in bs]) for j in [0,1]]
    margin=(fwd-rev).min(0)
    valid=np.isfinite(margin)
    choices=valid&(fwd.min(0)>0)&(margin>0)
    ix=np.argmax(np.where(choices,margin,-np.inf)) if choices.any() else -1
    cache[key]=ix,valid,choices,margin,bs,mi,mw,market,W
   ix,valid,choices,margin,bs,mi,mw,market,W=cache[key]
   if valid.sum()<2:continue
   qualified+=1
   if ix<0:continue
   L=inv==ix;T=~L
   assert not set(fam[L])&set(fam[T])
   num+=1; observed.update(ids.tolist())
   tw=w[T]/w[T].sum()
   def pair(z):
    return z,(z.sum(axis=-1,keepdims=True)-z)/(len(uf)-1)
   def standard(z,m):
    b=bs[-1]
    return (np.stack(pair(z),axis=-2)-b[2]-np.asarray(m)[...,None,None]*b[3])/b[4]
   j=t-d+252
   gp=r[t-19:t+1,ids]@W;mp=market[j-19:j+1]
   std=standard(gp,mp); lead,rest=std[-1,:,ix]
   mom=[pair(gp[-k:].sum(0)) for k in (1,5,10,20)]
   X=[mp[-k:].sum() for k in (1,5,10,20)]+[b[ix] for a1,b in mom]+[np.std(pair(gp)[1][:,ix]),np.log(len(uf))]+[a1[ix]-b[ix] for a1,b in mom]+[lead,rest,*std[-5:,:,ix].sum(0),margin[ix],lead*margin[ix],(lead-rest)*margin[ix]]
   assert np.isfinite(X).all()
   row=dict(area=area,date=str(dates[t].date()),t=t,cluster=g,n=len(ids),families=len(uf),nleaders=int(L.sum()),target_families=len(uf)-1,lead_ids=';'.join(a['names'][ids[L]]),target_ids=';'.join(a['names'][ids[T]]),fit_end=d-1,choices=int(choices.sum()),forward1=bs[0][0][ix],forward2=bs[1][0][ix],inverse1=bs[0][1][ix],inverse2=bs[1][1][ix])
   row.update({f'x{i}':float(x) for i,x in enumerate(X)})
   for h in H:
    end=t+h; key=str(h)
    row['y'+key]=np.nan;row['res'+key]=np.nan;row['last'+key]=end
    if end>=n:continue
    tgt=ids[T]; op=o[t+1,tgt]; cl=c[end,tgt]
    ok=np.isfinite(op)&(op>0)&good[t+1:end+1,tgt].all(0)
    if not ok.all(): continue
    y=wmean(np.log(cl/op),tw);row['y'+key]=y
    mo=o[t+1,mi];mc_=c[end,mi];mk=(mo>0)&np.isfinite(mo)&good[t+1:end+1,mi].all(0)
    if mk.any():row['res'+key]=y-wmean(np.log(mc_[mk]/mo[mk]),mw[mk])
   # Paired forward and reverse products, same units across both intervals.
   if np.isfinite(r[t+1,ids]).all() and (o[t+1,ids]>0).all() and np.isfinite(o[t+1,ids]).all() and np.isfinite(row['res1']):
    for period,u,m in [('cc',r[t+1,ids],market[j+1]),('oc',np.log(c[t+1,ids]/o[t+1,ids]),row['y1']-row['res1'])]:
     nz=standard(u@W,m)
     f=std[-1,0]*nz[1];rv=std[-1,1]*nz[0]
     other=valid.copy();other[ix]=False
     row.update({period+'_'+k:v for k,v in dict(forward=f[ix],inverse=rv[ix],placebo=f[other].mean(),own=lead*nz[0,ix],catchup=(lead-rest)*nz[1,ix],reversal=-(lead-rest)*nz[0,ix]).items()})
   rows.append(row)
  cov.append((area,str(dates[t].date()),len(market_ids),eligible,qualified,num,len(observed)))
 df=pd.DataFrame(rows);df.to_csv(root/(area+'_samples.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
 pd.DataFrame(cov,columns=['area','date','eligible','groups','qualified','selected','covered']).to_csv(root/(area+'_coverage.csv'),index=False)
 print(area,'done',len(df),len(cov),flush=True)
def estimate(x,m):
 # Joint regression with matching dates for leader and equal-weight rest
 ok=np.isfinite(x)
 others=ok.sum(1,keepdims=True)-ok.astype(int)
 y=(np.nansum(x,1,keepdims=True)-np.nan_to_num(x))/others.clip(1)
 mask=ok&(others>=2)
 z=np.stack([x,y],axis=1)
 z=np.where(mask[:,None,:],z,0);cnt=mask.sum(0).clip(1)
 a=z.sum(0)/cnt;mu=(m[:,None]*mask).sum(0)/cnt
 dm=(m[:,None]-mu)*mask
 beta=(z*dm[:,None,:]).sum(0)/(dm**2).sum(0).clip(1e-12)
 alpha=a-mu*beta
 e=(z-alpha-beta*m[:,None,None])*mask[:,None,:]
 sd=np.sqrt((e**2).sum(0)/cnt).clip(1e-8)
 pairs=mask[1:]&mask[:-1]; nn=pairs.sum(0)
 def rho(a,b):
  a=(a-(a*pairs).sum(0)/nn.clip(1))*pairs
  b=(b-(b*pairs).sum(0)/nn.clip(1))*pairs
  return np.where((nn>=100)&(sd.min(0)>1e-7),(a*b).sum(0)/np.sqrt((a*a).sum(0)*(b*b).sum(0)).clip(1e-16),np.nan)
 return rho(e[:-1,0],e[1:,1]),rho(e[:-1,1],e[1:,0]),alpha,beta,sd
if __name__=='__main__':
 import sys
 for m in sys.argv[1:] or ['TR','USA','EU']:generate(m)
