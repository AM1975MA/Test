import sys
sys.path.insert(0,'et163')
from data163 import prices, load
import numpy as np,pandas as pd
from scipy.sparse import csr_matrix
from pathlib import Path
D=Path('et164')
def average(x):
 h=np.isfinite(x);return np.nansum(x,axis=1)/np.maximum(h.sum(1),1)
def matrix(ix,n):
 i,j=np.where(ix>=0)
 return csr_matrix((np.ones(len(i)),(i,ix[i,j])),shape=(n,n))
def apply(x,W,minn=2):
 n=(W@np.isfinite(x).astype(float).T).T
 return (W@np.nan_to_num(x).T).T/np.where(n>=minn,n,np.nan)
def factors(A,family,rep):
 # Inputs ending before the first signal. Equal weight across family representatives.
 n=A.shape[1];m=len(A)
 ok=np.isfinite(A);count=ok.sum(0)
 keep=np.where(rep&(count>=60))[0]
 assert len(set(family[keep]))==len(keep)
 globalix=np.broadcast_to(keep,(n,len(keep)))
 same=family[:,None]==family[keep][None,:]
 def market(x):
  b=x[:,keep];ii=same.argmax(1);sub=b[:,ii]
  return (np.nansum(b,1)[:,None]-np.nan_to_num(sub)*same.any(1))/(np.isfinite(b).sum(1)[:,None]-np.isfinite(sub)*same.any(1))
 M=market(A)
 def center(X):
  T=np.where(ok,X,np.nan)
  return np.nan_to_num(T-np.nanmean(T,0))
 def slope(a,b):
  use=ok&np.isfinite(a)&np.isfinite(b)
  a=np.where(use,a,0);b=np.where(use,b,0)
  return np.where(use.sum(0)>=60,(a*b).sum(0)/np.maximum((b*b).sum(0),1e-14),0)
 Y=center(A);mc=center(M);bm=slope(Y,mc)
 R=Y-mc*bm
 U=(R/np.maximum(np.linalg.norm(R,axis=0),1e-10)).astype('f')
 sim=U.T@U[:,keep]
 sim[same]=-2;sim[count<60,:]=-2
 top=np.argsort(-sim,axis=1,kind='stable')[:,:20]
 near=np.where(np.take_along_axis(sim,top,axis=1)>0,keep[top],-1)
 near[(near>=0).sum(1)<2]=-1
 small=near[:,:5].copy();small[(near>=0).sum(1)<=5]=-1
 assert not (family[np.maximum(near,0)][near>=0]==np.broadcast_to(family[:,None],near.shape)[near>=0]).any()
 W=matrix(near,n);V=matrix(small,n)
 g=apply(A,W);s=apply(A,V)
 # Gram-Schmidt on available data, zero loading if inadequate history.
 gc=center(g);sc=center(s)
 gm=slope(gc,mc);gp=gc-gm*mc;bg=slope(R,gp)
 sm=slope(sc,mc);sp=sc-sm*mc;sg=slope(sp,gp);sp-=sg*gp
 bs=slope(R-bg*gp,sp)
 def project(X):
  market_r=market(X);group=apply(X,W)-gm*market_r
  sub=apply(X,V)-sm*market_r-sg*group
  return [np.nan_to_num(t)*b for t,b in zip([market_r,group,sub],[bm,bg,bs])]
 return project,np.column_stack([count,bm,bg,bs,(near>=0).sum(1),(small>=0).sum(1)]),near
def features(x,L):
 # return sequence ends one session before origin
 w=np.lib.stride_tricks.sliding_window_view(x,63,axis=0)[:L]
 p=w.cumsum(-1);e=p[:,:,-1]
 r=[w[:,:,-h:].sum(-1) for h in (5,21,63)]
 return np.stack(r+[w[:,:,-21:].std(-1),e-p.max(-1),p[:,:,-21:].mean(-1)-p[:,:,-22],r[0]-w[:,:,-10:-5].sum(-1),np.sign(w[:,:,-21:]).mean(-1)],axis=-1)
def run(m):
 f=load('forecast');f=f[f.ok&(f.market==m)]
 days,names,o,c,v=prices(m)
 c[c<=0]=np.nan;o[o<=0]=np.nan
 log=np.log(c);r=np.diff(log,axis=0,prepend=np.nan)
 dates=sorted(f.date.unique());rows=[];nets=[]
 for j,dt in enumerate(dates):
  p=f[f.date==dt].sort_values('ticker');ids=names.get_indexer(p.ticker);assert min(ids)>=0
  i=days.get_loc(dt);end=days.searchsorted(dates[j+1] if j<57 else '2026-11-01')
  L=end-i;n=len(ids)
  project,coef,near=factors(r[:i,ids],p.family_id.to_numpy(),p.rep.to_numpy())
  x=r[i-63:end-1,ids];comp=project(x)
  paths=[x,x-comp[0],x-comp[0]-comp[1],x-sum(comp)]+comp
  F=np.concatenate([features(a,L) for a in paths],axis=2).reshape(-1,56)
  k=np.arange(i,end)[:,None];q=ids[None,:]
  valid=(o[k,q]>0);y=np.zeros((L,n))
  for h in range(5):
   a=np.minimum(k+h,len(days)-1)
   valid&=(k+h<len(days))&(v[a,q]>0)&np.isfinite(log[a,q])
   y+=(log[a,q]-np.log(o[k,q]))/5
  y[~valid]=np.nan
  z=project(y);Y=np.stack([y,*z,y-sum(z)],axis=-1).reshape(-1,5)
  assert np.nanmax(abs(Y[:,1:].sum(1)-Y[:,0]))<1e-10
  np.savez(D/f'{m}{j}.npz',X=F.astype('f'),Y=Y,day=np.repeat(k.ravel(),n),tick=np.tile(ids,L),near=near,coef=coef)
  rows.append([m,dt,days[i-1].date(),n,L,valid.sum(),(coef[:,2]!=0).sum(),(coef[:,3]!=0).sum(),np.isfinite(F).all(1).sum()])
  if j%15==0:print(m,j,n,flush=True)
 pd.DataFrame(rows,columns='m date cutoff n days valid broad narrow complete'.split()).to_csv(D/f'calendar_{m}.csv',index=False)
if __name__=='__main__':run(sys.argv[1])
