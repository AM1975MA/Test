"""L04S1. Run from parent of prova, one process per instrument universe."""
import numpy as np,pandas as pd,glob,sys
from scipy.special import expit,ndtr,softmax
from scipy.optimize import minimize
from pathlib import Path
out=Path('run')
lam=.02
def solve(fun,w):
 r=minimize(fun,w,jac=True,method='L-BFGS-B',options=dict(maxiter=120,ftol=1e-10,gtol=1e-6))
 assert r.success or abs(r.jac).max()<2e-5,r.message
 return r.x
def probit(X,y,w,pen):
 t=2.*y.astype(float)-1
 w=w/w.sum()
 def fn(b):
  z=t*(X@b);p=ndtr(z).clip(1e-50)
  return -w@np.log(p)+.5*pen@(b*b),X.T@(-w*t*np.exp(-.5*z*z)/np.sqrt(2*np.pi)/p)+pen*b
 return solve(fn,np.zeros(X.shape[1]))
def multi(X,y,w):
 Y=np.eye(3)[y];w=w/w.sum()
 def fn(b):
  B=b.reshape(-1,3);P=softmax(X@B,axis=1)
  g=X.T@(w[:,None]*(P-Y));g[1:]+=lam*B[1:]
  return -w@np.log(P[np.arange(len(y)),y].clip(1e-50))+.5*lam*np.sum(B[1:]**2),g.ravel()
 return solve(fn,np.zeros(3*X.shape[1])).reshape(-1,3)
def ordered(X,y,w):
 # Probability of the observed ordered category, lower and upper thresholds.
 X=X[:,1:];w=w/w.sum()
 def fn(b):
  lo,mid,hi=b[:3];cuts=np.array([-np.inf,mid-np.exp(lo),mid,mid+np.exp(hi),np.inf])
  eta=X@b[3:];u=expit(cuts[y+1]-eta);l=expit(cuts[y]-eta)
  p=(u-l).clip(1e-30);du=-w*u*(1-u)/p;dl=w*l*(1-l)/p
  v=(np.bincount(y+1,du,minlength=5)+np.bincount(y,dl,minlength=5))[1:4]
  g=np.r_[-v[0]*np.exp(lo),sum(v),v[2]*np.exp(hi),X.T@(-du-dl)+lam*b[3:]]
  return -w@np.log(p)+.5*lam*(b[3:]@b[3:]),g
 b=solve(fn,np.zeros(X.shape[1]+3))
 return b
def metadata(m,a):
 f=pd.concat(pd.read_csv(p,usecols=['market','date','ticker','family_id','ok','f7']) for p in sorted(glob.glob('et119/out/forecast_*.csv.gz')))
 f=f[f.ok&(f.market==m)]
 tr=pd.read_csv(out/f'train_{m}.csv');tr=tr[tr.k==5]
 fam=[];keep=[];first=[];f7=[];names={}
 for t in tr.itertuples():
  r=f[f.date==t.date].sort_values('ticker');assert len(r)==t.N
  ids=a[a[:,0]==t.j,2].reshape(t.L,t.N);assert (ids==ids[0]).all()
  for i,s in zip(ids[0],r.ticker):assert names.setdefault(int(i),s)==s
  _,v=np.unique(r.family_id.to_numpy(),return_inverse=True)
  ix=np.argsort(v,kind='stable');counts=np.bincount(v);start=counts.cumsum()-counts
  n=len(counts);k=min(80,n);h=np.zeros((t.L,t.N),bool)
  for d in range(t.L):
   j=t.j*31+d
   u=((np.arange(k)+.5)*n/k).astype(int);u=(u+j)%n
   h[d,ix[start[u]+j%counts[u]]]=True
  fam.extend(np.tile(v,(t.L,1)).ravel());keep.extend(h.ravel())
  first.extend(np.repeat(np.arange(t.L)==0,t.N));f7.extend(np.tile(r.f7,t.L))
 return np.array(fam),np.array(keep),np.array(first),np.array(f7)
def design(x,k):
 vol=x[:,4].clip(1e-5,.2)
 return np.column_stack((x[:,[11,10,9]]/vol[:,None]/np.sqrt(k),np.log(vol))).clip(-10,10)
def expand(X,k):
 d=(k==1)*1.;e=(k==2)*1.
 return np.column_stack((X,d,e,X[:,1]*d,X[:,1]*e))
def fit(raw,y,w,test,days):
 w=w/w.sum();mu=w@raw;sd=np.sqrt(w@((raw-mu)**2)).clip(1e-7)
 def scale(z):return np.column_stack((np.ones(len(z)),((z-mu)/sd).clip(-6,6)))
 X=scale(raw);Z=scale(test);target=y>0;band=(abs(y)>=.03).astype(int)+(abs(y)>=.06)
 ex=band>0;cat=np.select([y<=-.03,y<=0,y<.03],[0,1,2],default=3)
 ed=days[ex].astype(int)
 we=1/np.bincount(ed)[ed]
 A=[]
 for cols in ([0,1,4],[0,1,2,4],[0,1,2,3,4]):
  xa=X[ex][:,cols];b=probit(xa,target[ex],we,np.r_[0,np.full(len(cols)-1,lam)])
  A.append(ndtr(Z[:,cols]@b))
 pen=np.r_[0,np.full(4,lam)]
 allA=ndtr(Z@probit(X,target,w,pen))
 W=softmax(Z@multi(X,band,w),axis=1)
 b=probit(expand(X,band),target,w,np.r_[pen,np.full(4,2*lam)])
 S=np.column_stack([ndtr(expand(Z,np.full(len(Z),j))@b) for j in range(3)])
 wp=W*S;ae=W[:,1:].sum(1);B=wp[:,1:].sum(1)/ae.clip(1e-15)
 c=ordered(X,cat,w);z=c[1]-Z[:,1:]@c[3:]
 down=expit(z-np.exp(c[0]));up=expit(-z-np.exp(c[2]));ce=down+up
 return np.column_stack([np.full(len(Z),np.average(target[ex],weights=we)),*A,B,up/ce.clip(1e-15),allA,wp.sum(1),expit(-z),ae,ce])
def run(m,k,meta):
 a=np.load(out/f'{m}{k}.npy',mmap_mode='r')
 old=np.load(f'et172/{m}{k}.npy',mmap_mode='r')
 assert np.array_equal(a[-len(old):],old,equal_nan=True)
 fam,keep,first,f7=meta
 j,d=a[:,:2].T
 if k==5:np.savez_compressed(Path('final')/f'meta{m}.npz',family=fam[j>=24],first=first[j>=24],f7=f7[j>=24])
 rows=np.flatnonzero(keep);xt=design(a[rows],k);day=d[rows];ends=day+k-1
 pred=[];logs=[]
 for t in range(24,58):
  p=np.flatnonzero(j==t);cut=d[p[0]];idx=np.flatnonzero(ends<cut)
  y=np.expm1(a[rows[idx],8]);ok=np.isfinite(y);idx=idx[ok];y=y[ok]
  assert ends[idx].max()<cut and (j[rows[idx]]<t).all()
  w=1/np.bincount(day[idx].astype(int))[day[idx].astype(int)]
  z=fit(xt[idx],y,w,design(a[p],k),day[idx])
  assert ((z>=0)&(z<=1)).all()
  pred.append(z);logs.append([m,k,t,int(cut),int(ends[idx].max()),len(idx),len(p)])
  if t in (24,40,57):
   shortened=a[:p[0],8]
   ii=np.flatnonzero(keep[:p[0]]&(d[:p[0]]+k-1<cut)&np.isfinite(shortened))
   assert np.array_equal(ii,rows[idx])
 np.save(Path('final')/f'pred{m}{k}.npy',np.vstack(pred).astype('float32'))
 pd.DataFrame(logs,columns='market k plan cutoff max_exit ntrain ntest'.split()).to_csv(Path('final')/f'log{m}{k}.csv',index=False)
 print(m,k,'ok',flush=True)
if __name__=='__main__':
 m=sys.argv[1];meta=metadata(m,np.load(out/f'{m}5.npy',mmap_mode='r'))
 for k in [20,10,5]:run(m,k,meta)

