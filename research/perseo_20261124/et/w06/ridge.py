import numpy as np,pandas as pd,sys,warnings
from pathlib import Path
sys.path.insert(0,'W03')
from ranking import feature,rank
warnings.filterwarnings('ignore',category=RuntimeWarning)
P=Path('W06')
lam=[.1,.01,1.]
def train(m):
 a=np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz')
 d=pd.DatetimeIndex(a['dates']);x=np.log(a['close'])
 D=pd.DatetimeIndex(np.load('tmp12/prices_'+m+'.npz')['dates'])
 o=d.get_loc(D[0]);hs=np.flatnonzero(~D.to_period('M').duplicated())[:-1]+1+o
 assert o>=127
 def group(X,j):
  ok,F,_=feature(X[j-127:j]);y=X[j+21]-X[j];a=ok&np.isfinite(y)
  if a.sum()<=10:return None
  b=F[a]-F[a].mean(0);v=rank(y[a])
  return b.T@b/a.sum(),b.T@v/a.sum()
 def calc(X,h,cache):
  g=[];last=-1
  for j in hs:
   if j+26>h:break
   if j not in cache:cache[j]=group(X,j)
   if cache[j] is not None:g.append(cache[j]);last=j+21
  if len(g)<12:return
  assert last<=h-5
  G=np.mean([v[0] for v in g],0);u=np.mean([v[1] for v in g],0)
  ok,F,_=feature(X[h-127:h]);B=np.array([np.linalg.solve(G+t*np.eye(9),u) for t in lam])
  s=F@B.T;order=np.argsort(-np.where(ok[:,None],s,-np.inf),axis=0,kind='stable')[:2].T
  assert ok[order].all()
  return order,last,len(g),B
 cache={};fits=[];pairs=[];rng=np.random.default_rng(6006);betas=[]
 for h in hs:
  r=calc(x[:h],h,cache)
  if r is None:continue
  pp,last,n,B=r
  alt=x[:h+30].copy();alt[h:]=rng.normal(size=alt[h:].shape)
  for y in (x[:h],alt):
   p2,l2,n2,b2=calc(y,h,{})
   assert l2==last and n2==n and np.array_equal(pp,p2) and np.array_equal(B,b2)
  pairs.append(pp);fits.append([m,d[h],d[h-1],d[last],n,h-last]);betas.append(B)
 z=np.load('W05/'+m+'/segnali.npz');I=hs[-len(fits):]-o
 assert np.array_equal(I,z['I']) and np.array_equal(np.array(pairs)[:,0],z['pairs'][:,0])
 np.savez_compressed(P/(m+'_fit.npz'),pair=pairs,I=I,betas=betas)
 pd.DataFrame(fits,columns='area esecuzione ultimo ultimo_target gruppi distanza'.split()).to_csv(P/(m+'_fit.csv'),index=False)
 print(m,len(fits),flush=True)
if __name__=='__main__':train(sys.argv[1])
