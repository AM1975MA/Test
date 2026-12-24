import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
import numpy as np,pandas as pd
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
from pathlib import Path
from math import ceil
root=Path('p12')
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
  if dates[t].year<2020 or t<180 or t+1>=n: continue
  if months[t]!=last:
   d=np.flatnonzero(months==months[t])[0]; last=months[t]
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
   market_ids=ids; market_fam=fam
  if not groups: continue
  num=0; observed=set()
  for g,(ids,fam) in enumerate(groups):
   # Complete recent trajectory, no missing observations in the last 30.
   valid=np.isfinite(r[t-29:t+1,ids]).all(0)
   ids=ids[valid]; fam=fam[valid]
   uf,inv,counts=np.unique(fam,return_inverse=True,return_counts=True)
   if len(uf)<4:continue
   w=1/counts[inv]; w/=w.sum()
   # Past scale before the trajectory; fixed through all four time points.
   old=r[t-166:t-20,ids]; sd=np.sqrt(np.nanmean(old**2,axis=0))
   if not np.isfinite(sd).all() or (sd<1e-6).any():continue
   # Time series of 3 momentum features. Each time point centered on cluster.
   hist=r[t-165:t+1,ids]; z=hist/sd
   z0=np.nan_to_num(z); cs=np.vstack([np.zeros((1,len(ids))),np.cumsum(z0,axis=0)])
   arr=np.stack([(cs[20:]-cs[20-k:-k])/np.sqrt(k) for k in (5,10,20)],axis=-1)
   # arr has 147 rows (t-146..t); train through t-21.
   arr=arr-np.einsum('tif,i->tf',arr,w)[:,None,:]
   train=arr[:-20]; flat=train.reshape(-1,3)
   wt=np.tile(w,len(train)); wt/=wt.sum()
   scale=np.sqrt(np.sum(flat**2*wt[:,None],axis=0)).clip(.02)
   nz=arr/scale
   F=train/scale; F=F.reshape(-1,3)
   mat=(F.T*wt)@F
   eig,V=np.linalg.eigh(mat); V=V[:,-2:]
   proj=nz@V
   pos=proj[-1]; vel=pos-proj[-6]; acc=vel-(proj[-6]-proj[-11])
   dist=np.linalg.norm(pos,axis=1); speed=np.linalg.norm(vel,axis=1)
   fscore=np.array([np.mean((dist+speed)[inv==i]) for i in range(len(uf))])
   lfam=np.argsort(-fscore,kind='stable')[:max(1,ceil(.2*len(uf)))]
   L=np.isin(inv,lfam); T=~L
   assert not set(fam[L])&set(fam[T])
   observed.update(ids.tolist()); num+=1
   lw=w[L]/w[L].sum(); tw=w[T]/w[T].sum()
   avg=lambda x,mask,ww:np.sum(x[...,mask]*ww,axis=-1)
   # Market outside entire cluster and fixed memberships, no overlap with target.
   mx=~np.isin(market_ids,ids)
   mi=market_ids[mx]; mf=market_fam[mx]
   if len(mi)<1: continue
   _,mm,mc=np.unique(mf,return_inverse=True,return_counts=True); mw=1/mc[mm]; mw/=mw.sum()
   market=[]
   for k in (5,10,20):
    y=r[t-k+1:t+1,mi]; ok=np.isfinite(y).all(0)
    market.append(wmean(y[:,ok].sum(0),mw[ok]) if ok.any() else 0.)
   group=[]; leaders=[]
   for k in (5,10,20):
    y=r[t-k+1:t+1,ids].sum(0)
    group.append(wmean(y[T],tw)); leaders.append(wmean(y[L],lw)-group[-1])
   b=np.r_[market,group,wmean(sd[T],tw),np.log(len(uf))]
   raw=np.r_[b,leaders]
   # Reconstruct projected vectors to fixed physical momentum axes, invariant to eigenvector signs.
   p=pos@V.T; vv=vel@V.T; aa=acc@V.T
   def diff(x):return lw@x[L]-tw@x[T]
   geom=np.r_[diff(p),diff(vv),diff(aa),lw@dist[L],lw@speed[L],
              lw@np.linalg.norm(acc[L],axis=1),eig[-2:].sum()/max(eig.sum(),1e-12)]
   # Alternate simple signed score, and within cluster geometry diagnostics.
   row=dict(area=area,date=str(dates[t].date()),t=t,cluster=g,n=len(ids),families=len(uf),nleaders=int(L.sum()),leader_families=len(lfam),target_families=len(uf)-len(lfam),lead_ids=';'.join(a['names'][ids[L]]),target_ids=';'.join(a['names'][ids[T]]),basis_month=last,fit_end=t-20,variance=float(geom[-1]),leadmom=leaders[0],targetmom=group[0])
   row.update({f'x{i}':float(x) for i,x in enumerate(np.r_[raw,geom])})
   for h in H:
    end=t+h; key=str(h)
    row['y'+key]=np.nan;row['res'+key]=np.nan;row['last'+key]=end
    if end>=n:continue
    tgt=ids[T]; op=o[t+1,tgt]; cl=c[end,tgt]
    ok=np.isfinite(op)&(op>0)&good[t+1:end+1,tgt].all(0)
    # Strictly same target for all candidates; no partial groups.
    if not ok.all(): continue
    y=wmean(np.log(cl/op),tw);row['y'+key]=y
    mo=o[t+1,mi];mc_=c[end,mi];mk=(mo>0)&np.isfinite(mo)&good[t+1:end+1,mi].all(0)
    if mk.any():row['res'+key]=y-wmean(np.log(mc_[mk]/mo[mk]),mw[mk])
   rows.append(row)
   for idx in ids[L]:ident.append((area,str(dates[t].date()),a['names'][idx],int(g)))
  cov.append((area,str(dates[t].date()),len(market_ids),num,len(observed)))
  if len(cov)%35==0:print(area, dates[t].date(),len(rows),flush=True)
 df=pd.DataFrame(rows);df.to_csv(root/(area+'_samples.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
 pd.DataFrame(cov,columns=['area','date','eligible','clusters','covered']).to_csv(root/(area+'_coverage.csv'),index=False)
 print(area,'done',len(df),len(cov),flush=True)
if __name__=='__main__':
 for m in ['TR','USA','EU']:generate(m)
