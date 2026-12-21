"""Sensibilità ai mesi condivisi, alle associazioni dei panieri e ai 90 abbinamenti estratti."""
from valuta import *
from selezione import grid
import ctypes as ct
fn=ct.CDLL(str(W/'boot.so')).resample
fn.argtypes=[ct.c_int]*3+[ct.c_void_p]*3;fn.restype=None
seed=20261221
def monthBlocks(nav,post,a):
 ii=I[a:]-I[a];r=[]
 for i,j in zip(ii,ii[1:]):
  before=np.column_stack([post[:,i],nav[:,i+1:j+1]])
  after=np.column_stack([post[:,i],post[:,i+1:j+1]])
  hi=before.max(1);lo=after.min(1)
  rat=np.min(after/np.maximum.accumulate(before,1),axis=1)
  r.append([post[:,j]/post[:,i],hi/post[:,i],lo/post[:,i],rat])
 return np.ascontiguousarray(np.array(r).transpose(2,0,1))
def boot(t,s,a):
 b,n=s.shape;z=np.empty((b,len(t),2))
 fn(b,n,len(t),s.ctypes.data,t.ctypes.data,z.ctypes.data)
 z[:,:,0]=z[:,:,0]**(1/yrs(a,N))-1
 return z
def seq(a,h):
 num=N-a
 rng=np.random.default_rng(seed+h)
 arr=(rng.integers(0,num,(4000,(num+h-1)//h,1))+np.arange(h))%num
 return np.ascontiguousarray(np.vstack([np.arange(num),arr.reshape(4000,-1)[:,:num]]),dtype='i')
def bootAll(n,k,a,s,res):
 p=load(n,VA);u=load('UNICA',VA)
 c,d,l,t,nav,post=path(p,s,a,full=True)
 cu,du,lu,tu,nu,pu=path(u,s,a,full=True)
 X=monthBlocks(nav,post,a);Y1=monthBlocks(nu,pu,a)
 omit=np.sort(l-lu,axis=1)[:,:-3].sum(1)*(N-a)/(N-a-3)/yrs(a,N)
 for h in [3,6,12]:
  ids=seq(a,h);v=boot(X,ids,a);y=boot(Y1,ids,a)
  for ar,ret,dd in [(v,c,d),(y,cu,du)]:
   np.testing.assert_allclose(ar[0],np.column_stack([ret,dd]),atol=1.e-10,rtol=0.)
  cg=np.median(v[:,:,0],axis=1);dd90=np.percentile(v[:,:,1],90,axis=1)
  dif=np.median(v[:,:,0]-y[:,:,0],axis=1)
  res.append([n,k,h,4000,cg[0],*np.percentile(cg[1:],[2.5,97.5]),dd90[0],*np.percentile(dd90[1:],[2.5,97.5]),dif[0],*np.percentile(dif[1:],[2.5,97.5]),np.mean((cg[1:]>.3)&(dd90[1:]<=.25)),np.median(omit),np.mean(omit>0)])
def pair(n,k,s):
 rng=np.random.default_rng(seed)
 p=load(n);weights=np.ascontiguousarray(WS[s:s+1]);v=[]
 for phase,rr in [('verifica',VA),('tutti',R)]:
  parts=[x[(x//100==j)] for x in [TR,VA] for j in range(3) if len(np.intersect1d(x,rr))]
  assert len(np.concatenate(parts))==len(rr)
  # Rispetta gli strati di selezione e di verifica anche sul totale.
  order=np.concatenate(parts)
  def perm():return np.concatenate([rng.permutation(seg) for seg in parts])
  runs=[]
  for j in range(0,500,10):
   zz=np.stack([np.column_stack([order,perm(),perm()]) for i in range(10)])
   pa=p[zz,np.arange(3)].reshape(-1,3,len(DATES))
   r=grid(np.ascontiguousarray(pa),ws=weights).reshape(10,len(rr),4,2)[:,:,3,:]
   runs.extend(np.stack([np.median(r[:,:,0]**(1/Y)-1,1),np.quantile(r[:,:,1],.9,axis=1)],1))
  c,d=np.array(runs).T
  v.append([n,k,phase,len(c),*np.percentile(c,[2.5,50,97.5]),*np.percentile(d,[2.5,50,97.5]),np.mean((c>.30)&(d<=.25))])
 return v
def main():
 tests=[('A00','lim25'),('A00','lim23'),('A00','terzi'),('A00','libera'),('S00','lim25'),('S00','libera'),('S00','lim23'),('A00','WF25'),('A00','WFterzi'),('S00','WF25'),('B10','WF25'),('S10','WF25'),('D00','minima'),('D00','terzi'),('B01','terzi'),('B00','terzi'),('D10','WF25'),('D00','WF25'),('A10','WF25')]
 res=[]
 for n,k in tests:
  s={**schedules(n),**plans(n)}[k]
  bootAll(n,k,24 if k.startswith('WF') else 0,s,res)
 save(pd.DataFrame(res,columns='regola scelta blocco n med med025 med975 dd90 dd025 dd975 deltaUnica delta025 delta975 frequenzaObiettivi medLogSenza3 winSenza3'.split()),'blocchi.csv')
 print('Blocchi OK',flush=True)
 a=[]
 for n,k in [a for a in tests if not a[1].startswith('WF')]:
  a.extend(pair(n,k,schedules(n)[k]));print('perm',n,k,flush=True)
 save(pd.DataFrame(a,columns='regola scelta campione n c025 c50 c975 d025 d50 d975 frequenzaObiettivi'.split()),'abbinamenti.csv')
if __name__=='__main__':main()
