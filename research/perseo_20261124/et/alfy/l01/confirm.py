from core import *
from scipy.stats import ttest_1samp
def run(h):
 log=[];all_paths=[]
 assert '19 passed' in (R/'replica.txt').read_text() and '22 tables OK' in (R/'replica.txt').read_text()
 for h in [h]:
  rng=np.random.default_rng([42,1013,h]);out=[]
  for chunk in range(256):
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
   prod=np.prod(steps[:,days[:,None]+2+np.arange(h)],axis=2)
   np.testing.assert_allclose(ret,prod,atol=1.e-12)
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
    if name=='A':ra=realized.mean(1)
    else:rb=realized.mean(1)
   out.append(np.column_stack(B+[rb,ra]))
   path[:,days[35]+1:]*=.4
   for a,c in zip(signals(path),[m,g,r]):np.testing.assert_array_equal(a[:,:36],c[:,:36])
   ma,ga,rr=signals(path)
   xb=design(ma,v,b,adv,s,ga,rr,alt,hold)
   altered=path[:,days+1+h]/path[:,days+1]
   op=np.take_along_axis(altered,hold,-1);np1=np.take_along_axis(altered,alt,-1)
   yb=trade(op,np1,np.take_along_axis(s,hold,-1),np.take_along_axis(s,alt,-1),op,np1)
   aa,ab=moments(xb,yb,np.ones_like(yb,bool))
   for f in [6,8]:
    p1=predict(x[:,ix],fit(xx.cumsum(1)[:,train],xy.cumsum(1)[:,train],f)[0])
    p2=predict(xb[:,ix],fit(aa.cumsum(1)[:,train],ab.cumsum(1)[:,train],f)[0])
    np.testing.assert_array_equal(p1[:,ix<=35],p2[:,ix<=35])
   assert noise_ic(future,future).mean()>.999
   if chunk%32==0:print(h,chunk,flush=True)
  z=np.vstack(out)
  for j,key in enumerate(['B_ic','B_sharpe','A_ic','A_sharpe','B_return','A_return']):
   t,p=ttest_1samp(z[:,j],0);log.append(dict(H=h,key=key,paths=len(z),mean=z[:,j].mean(),t=t,p=p))
  all_paths.append(pd.DataFrame(z,columns=['B_ic','B_sharpe','A_ic','A_sharpe','B_return','A_return']).assign(H=h))
 return all_paths[0]
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 verify()
 with ProcessPoolExecutor(max_workers=2) as pool:a=pd.concat(list(pool.map(run,[5,21])),ignore_index=True)
 a.to_parquet(P/'confirm.parquet',index=False)
 rows=[]
 for h,g in a.groupby('H'):
  for k in g.columns[:-1]:
   t,p=ttest_1samp(g[k],0)
   rows.append(dict(H=h,key=k,paths=len(g),mean=g[k].mean(),t=t,p=p))
 q=pd.DataFrame(rows);q.to_csv(R/'confirmation.csv',index=False);print(q,flush=True)
 assert q.p.min()>=.05
 (R/'confirmed.json').write_text(json.dumps({str(f):digest(f) for f in ['CONTROLLO.md','confirm.py',R/'confirmation.csv',R/'preflight.json']},indent=2)+'\n')
