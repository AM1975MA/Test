import numpy as np,pandas as pd,sys
from pathlib import Path
D=Path('et167')
models=dict(mean=[16],z=[0],motion=list(range(11)),dynamic=list(range(16)),mean_dynamic=list(range(16,32)),context=list(range(16))+list(range(32,40)))
def features(z,ids,mem):
 a,b,d,peak,integral=[np.array([mem.get(k,[np.nan,np.nan,0,0.,0.])[i] for k in ids]) for i in range(5)]
 vec=[];raw=[]
 for x in z:
  vel=x-a;acc=vel-(a-b)
  side=np.where(np.abs(x)>=1,np.sign(x),0)
  cont=(side*a>=1)&(side!=0)
  d=np.where(side==0,0,np.where(cont,d+1,1))
  peak=np.where(d>0,np.maximum(abs(x),np.where(cont,peak,0)),0)
  integral=np.where(d>0,np.where(cont,integral,0)+abs(x)-1,0)
  octant=4*(x>0)+2*(vel>0)+(acc>0)
  valid=np.isfinite(x+vel+acc)&(x*vel*acc!=0)
  octant=np.where(valid,octant,-1)
  vec.append(np.column_stack([x,vel,acc,*[octant==k for k in range(8)],side,side*np.log1p(d),side*peak,side*integral,side*(peak-abs(x))]))
  raw.append(np.column_stack([octant,d,peak,integral,np.isfinite(a)]))
  b=a;a=x
 mem.clear();mem.update(zip(ids,zip(a,b,d,peak,integral)))
 return np.stack(vec),np.stack(raw)
def panels(m):
 memories=[{},{}]
 for j in range(58):
  p=np.load(f'et165/{m}{j}.npz');q=np.load(f'et166/{m}{j}.npz')
  z=q['Z'].astype(float);g=p['g'];ids=p['tick'];y=np.expm1(q['end'])
  a,b=[features(z[:,:,l],ids,memories[l]) for l in range(2)]
  X=np.concatenate([a[0],b[0],p['B'][:,g,:8]],axis=-1)
  L,N=y.shape;day=np.arange(L)+int(p['first'])
  yield j,day,X,y,a[1],p,q
def label(y):return np.where(y>.003,2,np.where(y<-.003,0,1))
def run(m):
 H=np.zeros((84,84));logs=[];pending=None;pr=[];cl=[]
 for j,day,X,y,raw,p,q in panels(m):
  if pending is not None:
   a,b,c=pending
   good=(a+4<day[0])&np.isfinite(c);v=b[good];r=c[good]
   T=np.column_stack([np.ones(len(r)),np.nan_to_num(v),np.isfinite(v),np.eye(3)[label(r)]])
   H+=T.T@T
   last=a[good].max()+4;assert last<day[0]
   pending=tuple(t[a+4>=day[0]] for t in pending)
  if j>=24:
   n=H[0,0];mu=H[0,1:41]/H[0,41:81].clip(1);freq=H[0,81:]/n
   U=np.vstack([np.zeros((1,40)),np.eye(40),-np.diag(mu)])
   cov=U.T@H[:81,:81]@U/n;sd=np.sqrt(cov.diagonal().clip(1e-14))
   rhs=(U.T@H[:81,81:])/n/sd[:,None];A=cov/np.outer(sd,sd)
   x=np.nan_to_num((X.reshape(-1,40)-mu)/sd)
   prob=[];classes=[]
   for cols in models.values():
    w=np.linalg.solve(A[np.ix_(cols,cols)]+np.eye(len(cols))*.01,rhs[cols])
    z=x[:,cols]@w+freq
    assert np.isfinite(z).all() and abs(z.sum(1)-1).max()<1e-7
    prob.append(z[:,2]-z[:,0]);classes.append((z/freq).argmax(1))
   pr.append(np.array(prob).T.astype('f'));cl.append(np.array(classes).T.astype('b'))
   logs.append([j,int(n),last,day[0],len(x),*freq])
  new=np.repeat(day,y.shape[1]),X.reshape(-1,40),y.ravel()
  pending=new if pending is None else tuple(np.concatenate([t,z]) for t,z in zip(pending,new))
 pd.DataFrame(logs,columns='j training last_label first predictions sell hold buy'.split()).to_csv(D/f'train_{m}.csv',index=False)
 np.savez_compressed(D/f'pred_{m}.npz',score=np.vstack(pr),decision=np.vstack(cl))
if __name__=='__main__':run(sys.argv[1])
