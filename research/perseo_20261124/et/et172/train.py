import numpy as np,pandas as pd,sys
from scipy.sparse import csr_matrix
from pathlib import Path
sys.path.insert(0,'et166')
from data import prices,load
D=Path('et172')
def beta(y,x):
 ok=np.isfinite(y+x);n=ok.sum(0).clip(1)
 a=np.where(ok,x,0);b=np.where(ok,y,0)
 return ((a*b).sum(0)-a.sum(0)*b.sum(0)/n)/((a*a).sum(0)-a.sum(0)**2/n).clip(1e-12)
def features(x,L):
 out=[]
 for k in (5,20,60):
  a=np.lib.stride_tricks.sliding_window_view(x[120-k:-1],k,axis=0)
  s=np.nanstd(a,axis=2).clip(.00001,.2)
  z=np.nansum(a,axis=2)
  out.extend([np.log(s*100),z/s/np.sqrt(k),z/np.nansum(abs(a),axis=2).clip(1e-9)])
 out.extend([x[119:-1]/s,abs(x[119:-1])/s])
 return np.nan_to_num(np.stack(out,2).clip(-8,8)),np.nan_to_num(s,nan=.01)
class Fit:
 def __init__(self):self.h=np.zeros((13,13));self.pending=[]
 def run(self,day,k,x,s,y):
  carry=[]
  for t,b,c in self.pending:
   use=t<day[0];ok=use&np.isfinite(c)
   z=np.column_stack([np.ones(ok.sum()),b[ok],c[ok].clip(-5,5)])
   self.h+=z.T@z
   if (~use).any():carry.append((t[~use],b[~use],c[~use]))
  self.pending=carry+[(np.repeat(day+k-1,y.shape[1]),x.reshape(-1,11),(y/s/np.sqrt(k)).ravel())]
  if self.h[0,0]==0:return y*0
  H=self.h/self.h[0,0];mu=H[0,1:-1];avg=H[0,-1];C=H[1:-1,1:-1]-np.outer(mu,mu)
  sd=C.diagonal().clip(1e-12)**.5
  w=np.linalg.solve(C/np.outer(sd,sd)+.01*np.eye(11),(H[1:-1,-1]-mu*avg)/sd)
  return (avg+((x-mu)/sd)@w)*s*np.sqrt(k)
def run(m):
 dates,names,o,c,v=prices(m);c[c<=0]=np.nan;o[o<=0]=np.nan
 r=np.diff(np.log(c),axis=0,prepend=np.nan)
 F=load('forecast');F=F[F.ok&(F.market==m)]
 models={k:[Fit() for _ in range(4)] for k in [5,10,20]}
 res={k:[] for k in models};logs=[];n=0
 for j,dt in enumerate(sorted(F.date.unique())):
  p=np.load(f'et165/{m}{j}.npz');g=p['g'];ids=p['tick'];i=int(p['first']);L,N=p['yi'].shape;n+=N
  day=np.arange(i,i+L);a=r[i-120:i+L,ids]
  assert len(a)==120+L and dates[i]==pd.Timestamp(dt)
  f=F[F.date==dt].sort_values('ticker');assert np.array_equal(names[ids],f.ticker)
  _,ix,cnt=np.unique(f.family_id,return_inverse=True,return_counts=True)
  W=csr_matrix((1/cnt[ix],(g,np.arange(N))))
  def factors(x):
   num=(W@np.nan_to_num(x).T).T;den=(W@np.isfinite(x).astype(float).T).T
   market=num.sum(1,keepdims=True)/den.sum(1,keepdims=True).clip(1)
   return market,num/np.where(den>0,den,np.nan)
  M,G=factors(a);b=beta(G[:120],M[:120]);G=G-M*b
  B=beta(a[:120],M[:120]);C=beta(a[:120]-M[:120]*B,G[:120,g])
  R=a-M*B-G[:,g]*C
  X=[features(t,L) for t in (M,G,R,a)]
  for k,mods in models.items():
   t=day[:,None]+k-1
   y=np.log(c[np.minimum(t,len(c)-1),ids]/o[day[:,None],ids])
   obs=np.logical_and.reduce([v[np.minimum(day[:,None]+h,len(c)-1),ids]>0 for h in range(k)])
   y[(t>=len(c))|~obs]=np.nan
   mkt,grp=factors(y);grp-=mkt*b
   rem=y-mkt*B-grp[:,g]*C
   targets=[mkt,grp,rem,y]
   preds=[mod.run(day,k,*x,yy) for mod,x,yy in zip(mods,X,targets)]
   if j<24:continue
   def split(t):
    return [t[0]*B,t[1][:,g]*C,t[2],t[3]]
   parts=split(targets);out=split(preds)
   assert np.allclose(sum(parts[:3]),y,equal_nan=True) and np.isfinite(out).all()
   logs.append([m,j,k,dt,N,L,np.isfinite(y).sum(),*[mod.h[0,0] for mod in mods]])
   res[k].append(np.column_stack([np.full(L*N,j),np.repeat(day,N),np.tile(ids,L),np.tile(g,L),X[3][1].ravel(),*[q.ravel() for q in parts+out],np.repeat(mkt[:,0],N),np.repeat(preds[0][:,0],N),grp[:,g].ravel(),preds[1][:,g].ravel()]))
 print(m,n,flush=True)
 pd.DataFrame(logs,columns='m j k date N L valid trainM trainG trainR trainETF'.split()).to_csv(D/f'train_{m}.csv',index=False)
 for k,x in res.items():np.save(D/f'{m}{k}.npy',np.vstack(x))
if __name__=='__main__':run(sys.argv[1])
