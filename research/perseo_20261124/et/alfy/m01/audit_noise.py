"""Independent check of ALFY-01M simulation. Cannot authorize any later stage."""
from pathlib import Path
import numpy as np,pandas as pd,json,hashlib
from scipy.stats import spearmanr,ttest_1samp
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
P=Path('private');R=Path('results')
names=['price_ic','price_sharpe','flow_ic','flow_sharpe']
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def predict(x,y,dim):
 # k equal-weight assets per date, centered normal equations in standardized coordinates.
 z=x[...,:dim]
 n,T,k,d=z.shape
 a=np.arange(22,T)
 end=a-2
 sc=end[None,:,None]
 def agg(q):return np.cumsum(q,axis=1)[:,end-1]
 mx=agg(z.mean(2))/sc
 my=agg(y.mean(2))/sc[:,:,0]
 m2=agg(z.swapaxes(-1,-2)@z)/k-end[None,:,None,None]*(mx[...,None]*mx[...,None,:])
 xy=agg((z*y[...,None]).mean(2))-sc*mx*my[...,None]
 sd=np.sqrt(np.diagonal(m2,axis1=-2,axis2=-1)/sc)
 lhs=m2/(sd[...,None]*sd[...,None,:])+20*np.eye(d)
 b=np.linalg.solve(lhs,(xy/sd)[...,None])
 return my[...,None]+(((z[:,a]-mx[:,:,None,:])/sd[:,:,None,:])@b)[...,0]
def extract(d,f,r):
 # For signal i, log increments i+1, i+2, i+3 are observed, i+5 is the label.
 m=np.expm1(d[:,1:-4]+d[:,2:-3]+d[:,3:-2])
 group=np.repeat(f.reshape(len(d),60,5,4).mean(-1),4,axis=2)
 x=np.concatenate([m[...,None],r,group[...,None],(f-group)[...,None]],axis=-1)
 ret=np.expm1(d[:,5:])
 return x,ret-ret.mean(2,keepdims=True)
def metrics(x,y,q,a):
 v=y[:,22:]
 ix=q.argmax(-1)
 active=np.take_along_axis(v,ix[...,None],axis=-1)[...,0]
 scores=q.argsort(-1).argsort(-1)-9.5
 labels=v.argsort(-1).argsort(-1)-9.5
 assert (np.diff(np.sort(q,axis=-1),axis=-1)>0).all()
 ic=(scores*labels).sum(-1)/665.
 return ic.mean(1),active.mean(1)*np.sqrt(252/a)/active.std(axis=1,ddof=1)
def sentinel(x,y,q,d,f,r,k,h):
 drift=0.
 for j in [22,33,59]:
  last=j-3
  assert last*h+1+h+h<j*h
  m=x[0,:j-2,:,:k].reshape(-1,k)
  b=y[0,:j-2].reshape(-1)
  sc=StandardScaler().fit(m)
  reg=Ridge(alpha=20.,solver='svd').fit(sc.transform(m),b,sample_weight=np.full(len(b),.05))
  val=reg.predict(sc.transform(x[0,j,:,:k]))
  drift=max(drift,abs(val-q[0,j-22]).max())
  assert drift<1.e-10
  assert np.isclose(spearmanr(val,y[0,j]).statistic,((val.argsort().argsort()-9.5)*(y[0,j].argsort().argsort()-9.5)).sum()/665.)
 cut=36
 d2=d.copy();d2[:,cut+4:,0]+=.09
 f2=f.copy();f2[:,cut+1:,1]*=-3.
 x2,y2=extract(d2,f2,r)
 w=predict(x2,y2,k)
 np.testing.assert_array_equal(q[:,:cut-21],w[:,:cut-21])
 assert abs(q[:,cut-21:]-w[:,cut-21:]).max()>.00001
 y2=y.copy();y2[:,cut-2:,3]+=1.
 pred=predict(x,y2,k)
 np.testing.assert_array_equal(q[:,:cut-21],pred[:,:cut-21])
 assert metrics(x,y,y[:,22:],h)[0].min()>.999
 return drift
def run():
 log=[];record=[];drifts=[];old=pd.read_parquet(P/'noise.parquet')
 for h in (21,5):
  for seed,count in [(1014,64),(1015,256)]:
   rng=np.random.default_rng([42,seed,h]);buf=[]
   for i in range(count):
    d=rng.normal(-.5*.01**2*h,.01*np.sqrt(h),(24,65,20))
    f=rng.normal(size=(24,60,20));r=rng.normal(size=(24,60,20,3))
    x,y=extract(d,f,r)
    result=[]
    for k in (4,6):
     q=predict(x,y,k)
     result.extend(metrics(x,y,q,h))
     if i in (0,count-1):drifts.append(sentinel(x,y,q,d,f,r,k,h))
    buf.append(np.column_stack(result))
   a=np.vstack(buf)
   if seed==1014:
    baseline=old[old.H==h][names].to_numpy()
    np.testing.assert_allclose(a,baseline,atol=1.e-10,rtol=0.)
    print('independent replication',h,np.max(abs(a-baseline)),flush=True)
   else:
    record.append(pd.DataFrame(a,columns=names).assign(H=h))
    for sample,z in [('replica',a),('pooled',np.vstack([baseline,a]))]:
     for j,key in enumerate(names):
      t,p=ttest_1samp(z[:,j],0);log.append(dict(H=h,key=key,sample=sample,n=len(z),mean=z[:,j].mean(),t=t,p=p))
 df=pd.DataFrame(log)
 for sample,v in df.groupby('sample'):
  q=v.sort_values('p')
  df.loc[q.index,'holm']=(q.p*np.arange(len(q),0,-1)).cummax().clip(upper=1)
 df.to_csv(R/'confirmation.csv',index=False)
 pd.concat(record).to_parquet(P/'confirmation.parquet',index=False)
 ok=bool((df.holm>=.05).all() and (df[(df.H==5)&(df.key=='price_ic')].p>=.05).all())
 out=dict(confirmed_checks=ok,first_gate=False,sentinel_max_drift=float(max(drifts)),sentinels=len(drifts),sha={str(f):digest(f) for f in ['PIANO.md','CONTROLLO.md','core_m.py','audit_noise.py','noise_m.py',R/'parent.json',R/'noise.csv',R/'confirmation.csv',R/'replica.txt',R/'parent_manifest.txt']})
 (R/'confirmation.json').write_text(json.dumps(out,indent=2)+'\n')
 print(df.round(6).to_string(index=False),ok,flush=True)
if __name__=='__main__':run()
