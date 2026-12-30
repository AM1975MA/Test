from core import *
from scipy.stats import ttest_1samp
def run():
 log=[];all_paths=[]
 assert '19 passed' in (R/'replica.txt').read_text() and '22 tables OK' in (R/'replica.txt').read_text()
 for h in [5,21]:
  rng=np.random.default_rng([42,1012,h]);out=[]
  for chunk in range(32):
   n=16;T=68;k=24;days=65+np.arange(T)*h
   steps=1+rng.normal(0,.01,(n,days[-1]+h+2,k))
   path=steps.cumprod(axis=1)
   def signals(p):
    mom=p[:,days]/p[:,days-63]-1
    s=p[:,days]/p[:,days-21]-1
    grp=np.repeat(s.reshape(n,T,6,4).mean(-1),4,axis=-1)
    return mom,grp,s-grp
   m,g,r=signals(path)
   ret=path[:,days+1+h]/path[:,days+1]
   hold=np.roll(m.argmax(-1),1,axis=1)[...,None];hold[:,0]=0
   alt=np.argsort(-np.where(np.arange(k)==hold,-np.inf,m),axis=-1)[...,:12]
   v,b,adv,s=[rng.uniform(.1,2,(n,T,k))*scale for scale in [.01,1,1e7,20]]
   x=design(m,v,b,adv,s,g,r,alt,hold)
   prev=np.take_along_axis(ret,hold,axis=-1);future=np.take_along_axis(ret,alt,axis=-1)
   y=trade(prev,future,np.take_along_axis(s,hold,-1),np.take_along_axis(s,alt,-1),prev,future)
   xx,xy=moments(x,y,np.ones_like(y,bool))
   # last label j−3 matures at j−2 plus one day, leaving >= H whole sessions.
   ix=np.arange(22,T);train=ix-3
   assert np.all(days[train]+1+2*h<days[ix])
   B=[]
   for name,f in [('B',6),('A',8)]:
    theta=fit(xx.cumsum(1)[:,train],xy.cumsum(1)[:,train],f)[0]
    score=predict(x[:,ix],theta)
    ic=noise_ic(score,future[:,ix]).mean(1)
    realized=np.take_along_axis(future[:,ix],score.argmax(-1)[...,None],-1)[...,0]-1
    B.extend([ic,realized.mean(1)/realized.std(1,ddof=1)*np.sqrt(252/h)])
   out.append(np.column_stack(B))
   path[:,days[35]+1:]*=.4
   for a,c in zip(signals(path),[m,g,r]):np.testing.assert_array_equal(a[:,:36],c[:,:36])
   assert noise_ic(future,future).mean()>.999
  z=np.vstack(out)
  for j,key in enumerate(['B_ic','B_sharpe','A_ic','A_sharpe']):
   t,p=ttest_1samp(z[:,j],0);log.append(dict(H=h,key=key,paths=len(z),mean=z[:,j].mean(),t=t,p=p))
  all_paths.append(pd.DataFrame(z,columns=['B_ic','B_sharpe','A_ic','A_sharpe']).assign(H=h))
 a=pd.DataFrame(log);a['holm']=holm(a.p);print(a.to_string(index=False),flush=True)
 a.to_csv(R/'random.csv',index=False)
 pd.concat(all_paths).to_parquet(P/'random.parquet',index=False)
 assert a.holm.min()>=.05
 (R/'preflight.json').write_text(json.dumps(dict(ok=True,sha={str(f):digest(f) for f in ['PIANO.md','core.py','noise.py',R/'random.csv',R/'parent_manifest.txt',R/'parent.json',R/'replica.txt']}),indent=2)+'\n')
if __name__=='__main__':run()
