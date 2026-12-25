"""Il processo legge un solo pannello di chiusure locali. Nessun input di risultati esterni."""
import numpy as np,pandas as pd,warnings,hashlib
from scipy.stats import rankdata
from pathlib import Path
warnings.filterwarnings('ignore',category=RuntimeWarning)
R=Path('W03');grid=[.01,.1,1.]
def rank(x):
 z=rankdata(x,nan_policy='omit')
 return np.nan_to_num((z/np.nanmean(z)-1)*np.sqrt(3))
def feature(x):
 r=np.diff(x,axis=0);ok=np.isfinite(x[-1])&(np.isfinite(r).sum(0)>=100)
 z=[x[-1]-x[-1-k] for k in (5,21,63,126)]
 z+=[np.nanstd(r[-21:],0),np.nanstd(r,0),x[-1]-np.nanmax(x[-63:],0),np.nanmean(np.minimum(r,0)**2,0)**.5,np.nanmean(r[-63:]>0,0)]
 return ok,np.column_stack([rank(np.where(ok,y,np.nan)) for y in z]),z[2]
lam=[.1,.01,1.]
labels=[f'{t}{j}{s}' for s in ['L','C'] for t in ['R','Q'] for j in ('10','01','100')]
def percentile(y):
 return (rankdata(y)-.5)/len(y)
def pick(X,ok,B,beta):
 scores=B@beta
 tops=np.argsort(-np.where(ok[:,None],scores,-np.inf),axis=0,kind='stable')[:10].T
 assert ok[tops].all()
 r=np.diff(X[-64:],axis=0)
 a=r[:,tops[:,0],None];b=r[:,tops[:,1:]]
 mask=np.isfinite(a)&np.isfinite(b);nn=mask.sum(0)
 u=np.where(mask,a,0.);v=np.where(mask,b,0.)
 u-=u.sum(0)/nn;v-=v.sum(0)/nn
 rho=np.where(mask,u*v,0.).sum(0)/np.sqrt(np.where(mask,u*u,0.).sum(0)*np.where(mask,v*v,0.).sum(0))
 pass2=(nn>=45)&(rho<.80)
 other=tops[np.arange(6),pass2.argmax(1)+1]
 return np.vstack([tops[:,:2],np.c_[tops[:,0],other]]),scores
def rolling(x,hs):
 # x si ferma prima della decisione se la chiamata è su un prefisso.
 waiting=[];cache=[];pred={};assess={};fits={};gaps=[];skips=[]
 for h in hs:
  while waiting and waiting[0][0]+26<=h:
   j,ok,B,p,s=waiting.pop(0)
   assert j+21<=h-5
   y=x[j+21]-x[j];good=ok&np.isfinite(y)
   if good.sum()<=10:
    skips.append(j);continue
   b=B[good];b=b-b.mean(0)
   z=rank(y[good]);val=percentile(y[good])
   z4=val**4;z4=(z4-z4.mean())/z4.std()
   cache.append((j,b.T@b/len(b),b.T@z/len(b),b.T@z4/len(b)))
   if p is not None:
    pct=np.full(len(y),.5);pct[good]=val
    ic=np.array([np.corrcoef(rank(a[good]),z)[0,1] for a in s[:,:3].T])
    assess[j]=(pct[p].mean(1),ic,good[p].sum(1))
  assert h<=len(x)
  X=x[h-127:h]
  ok,B,_=feature(X)
  p=s=None
  if len(cache)>=12:
   G,U,V=[np.mean([v[k] for v in cache],0) for k in (1,2,3)]
   beta=np.stack([np.linalg.solve(G+a*np.eye(9),q) for q in (U,V) for a in lam],1)
   p,s=pick(X,ok,B,beta)
   pred[h]=p
   fits[h]=(len(cache),cache[-1][0]+21,hashlib.sha256(s[ok].tobytes()).hexdigest())
   assert fits[h][1]<=h-5
   if len(assess)>=12:
    for j in assess:
     assert fits[j][1]<=j-5 and j+21<=h-5
     if h>=hs[27]:gaps.append([h,j,fits[j][0],fits[j][1],j+21,j-fits[j][1],h-j-21])
  waiting.append((h,ok,B,p,s))
 return pred,assess,fits,gaps,skips
def choose(assess,h):
 keys=[j for j in assess if j+26<=h]
 assert len(keys)>=12
 avg,ic=[np.mean([assess[j][i] for j in keys],axis=0) for i in [0,1]]
 assert np.isfinite(avg).all() and np.isfinite(ic).all()
 return dict(R=0,N=int(ic.argmax()),T=int(avg[:3].argmax()),D=int(avg[:6].argmax()),P=int(avg.argmax())),avg,len(keys)
