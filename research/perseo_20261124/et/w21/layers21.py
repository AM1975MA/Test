"""W21. Conti separati e parametri esclusivamente da prefissi interni."""
import os,sys,inspect
from pathlib import Path
import numpy as np
import pandas as pd
import multiprocessing as mp
root=Path.cwd()
sys.path.insert(0,str(root/'W20'))
import motore as A
from motore import C, model, conto, groups, M, U, fields, stress
from separa import layers
out=root/'W21'
priv=out/'privato'
priv.mkdir(exist_ok=True)
labels=['L%02d'%j for j in range(8,15)]
grid=[[1.,.5,1.5],[1.,1.05,1.15],[0.,.02,.05],[0.,.15,.30],
      ['D','pari','standard','pari_standard'],['dinamico','fisso','x0.8','x1.2'],[0,-1,1]]
# Solo i due tempi di SHOCK_DEPTH cambiano in simula. I vincoli di cassa restano identici.
src=inspect.getsource(conto.simula)
src=src[:src.index('    if np.shape(dist)')]+src[src.index('    cash=10000.'):]
a='gates[j]=(k+(4 if deep else 2),k+(7 if deep else 4),.5*(ref+raw))'
b='gates[j]=(k+(4 if deep else 2)+dist.shift[h],k+(7 if deep else 4)+dist.shift[h],.5*(ref+raw))'
assert src.count(a)==1
env=dict(conto.__dict__)
exec(src.replace(a,b),env)
sim=env['simula']
class Distance:
 def __init__(self,m,code,gate):
  self.val=conto.carica(m)['dist']
  self.k=np.take([1.,0.,.8,1.2],code)
  self.shift=np.take([0,-1,1],gate)
 def __getitem__(self,ij):
  h,j=ij;w=self.k[h]
  if np.ndim(h):return np.where(w==0,.055,w*self.val[h,j])
  return (self.val[h,j]*w) if w else .055

def run(m,plan,start,end,sc='base',audit=False):
 ids,w,mode,br,cap,shock,gate=plan
 lag,bp,slip,volume=stress[sc]
 ds=Distance(m,br,gate)
 v,f,lim=sim(m,ids,w,mode,ds,cap,start,end,lag=lag,bp=bp,slip=slip,volume=volume,intere=1,shock=shock)
 if audit:
  er,cash=C.check(m,start,end,v,f,ds,1,lag,bp,slip,volume,m=='TR')
  return v,f,lim,er,cash
 return v,f

def weights(raw,lib,cash):
 # Il totale mantiene l'ordine di somma IEEE di W20 per poter verificare i pareggi.
 q=np.sort(raw,axis=2)
 count=(q[:,:,None,:]==q[:,None,:,:]).all(-1).sum(-1)
 ids,w=lib[:2];rows=np.arange(len(q))
 vals=[];totals=[]
 for alpha in grid[0]:
  wd=1/count if alpha==1 else count**(-alpha)
  wd/=wd.sum(1,keepdims=True)
  mat=np.zeros((len(q),cash+2))
  np.add.at(mat,(rows[None,:,None],ids),w*wd.T[:,:,None]);mat[:,cash:]=0
  totals.append(mat.sum(1))
  if not vals:
   n=(mat>0).sum(1);cnt=n.max()
   col=np.full((len(n),cnt),cash,int)
   rr,jj=np.nonzero(mat);col[rr,np.arange(len(rr))-np.repeat(n.cumsum()-n,n)]=jj
  vals.append(mat[rows[:,None],col])
 return col,np.array(vals),np.array(totals)

def rank(col,vals,total,code,cash,start):
 n=len(col);idx=np.arange(n)
 v=vals[code[:,0],idx];t=total[code[:,0],idx];prem=np.take(grid[1],code[:,1])
 ids=np.full((n,2),cash,int);w=np.zeros((n,2))
 if np.all(prem==1):
  a=v.copy()
  for k in (0,1):
   j=a.argmax(1);s=a[idx,j];ids[:,k]=np.where(s>0,col[idx,j],cash);w[:,k]=s;a[idx,j]=-1
 else:
  for i in range(n):
   z=v[i].copy()
   if i>=start and prem[i]!=1 and i:
    z[(col[i]==ids[i-1,0])|(col[i]==ids[i-1,1])]*=prem[i]
   for k in (0,1):
    j=z.argmax()
    if z[j]<=0:break
    ids[i,k]=col[i,j];w[i,k]=v[i,j];z[j]=-1
 w*= (t/np.where(t>0,w.sum(1),1.))[:,None]
 np.testing.assert_allclose(w.sum(1),t,rtol=0,atol=2e-15)
 return ids,w

def depend(m,ids,cash,first):
 # Solo rendimenti da chiusure anteriori al segnale, nessun riempimento di assenze.
 r,_,_,offset=C.raw[m]
 i=np.flatnonzero((ids[:,1]<cash)&(np.arange(len(ids))>=first))
 h=i[:,None]+offset-np.arange(63,0,-1)
 assert h.min(initial=0)>=0 and (h<i[:,None]+offset).all()
 x=r[h,ids[i,0,None]];y=r[h,ids[i,1,None]]
 ok=np.isfinite(x)&np.isfinite(y)
 x=np.where(ok,x,np.nan);y=np.where(ok,y,np.nan)
 x-=np.nanmean(x,axis=1,keepdims=True);y-=np.nanmean(y,axis=1,keepdims=True)
 den=np.sqrt(np.nansum(x*x,1)*np.nansum(y*y,1))
 rho=np.divide(np.nansum(x*y,1),den,out=np.zeros(len(i)),where=den>0)
 flag=np.zeros(len(ids),bool);flag[i]=(ok.sum(1)>=42)&(rho>=.8)
 return flag

def band(ids,w,thr,start):
 new=w.copy()
 for i in range(start+1,len(w)):
  if thr[i]==0:continue
  if ids[i,0]==ids[i-1,0] and ids[i,1]==ids[i-1,1]:last=new[i-1]
  elif ids[i,0]==ids[i-1,1] and ids[i,1]==ids[i-1,0]:last=new[i-1,::-1]
  else:continue
  if w[i].sum()+1e-12>=last.sum() and np.abs(w[i]-last).max()<thr[i]:new[i]=last
 return new

class Factory:
 def __init__(self,m,z,raw,lib,init):
  self.m=m;self.z=z;self.init=init
  self.v=weights(raw,lib,z.cash)
  self.common=C.ensemble(lib,z.cash)[2:]
  assert self.common[1].all()
  self.cache={}
 def make(self,c):
  key=c[:,:2].tobytes()
  if key not in self.cache:
   ids,w=rank(*self.v,c,self.z.cash,self.init)
   self.cache[key]=ids,w,depend(self.m,ids,self.z.cash,self.init)
  ids,w,dep=self.cache[key]
  mode,br,cap,shock=self.common
  # Confronti alle estremità di W20B.
  b=w.copy()
  for j in (1,2,3):
   mask=c[:,4]==j
   if mask.any():
    b[mask]=layers((ids,w,*self.common),int(j==2),int(j==1),True)[1][mask]
  b*=(1-dep*np.take(grid[3],c[:,3]))[:,None]
  if c[:,2].any():b=band(ids,b,np.take(grid[2],c[:,2]),self.init)
  assert np.all((b>0)==(ids<self.z.cash)) and np.all(b>=0) and b.sum(1).max()<=1+1e-10
  return ids,b,mode,c[:,5],cap,shock,c[:,6]

def tune(past):
 # Una serie per opzione. Il chiamante passa soltanto il prefisso fino al taglio.
 assert (past[:,0]==10000).all() and np.isfinite(past).all() and past.min()>0
 log=np.log(past[:,-1]/10000)
 dd=np.log((past/np.maximum.accumulate(past,1)).min(1))
 score=log+dd
 pick=score.argmax()
 return (int(pick) if score[pick]>score[0]+.02 else 0),score

def control(pl):
 ids,w,mode,br,cap,shock=pl
 return ids,w,mode,(~br.astype(bool)).astype(int),cap,shock,np.zeros(len(w),int)
def extract(group):
 pp={}
 for m in M:
  with np.load(A.W/'piani'/group/(m+'_B.npz')) as f:pp[m]={k:f[k] for k in f.files}
 def supply(m,typ):return pp[m][typ],pp[m][typ+'_mode']
 model.choices=supply
 pred=model.train(('NO_CLUSTER',0))
 np.testing.assert_allclose(pred,np.load(A.W/'ris'/group/'s11_B.npy'),rtol=0,atol=1.e-10)
 return pp,pred
