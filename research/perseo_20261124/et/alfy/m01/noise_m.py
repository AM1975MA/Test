from core_m import *
from scipy.stats import ttest_1samp
def run():
 gate()
 assert '8 passed' in (R/'replica.txt').read_text() and '14 tables OK' in (R/'replica.txt').read_text()
 rows=[];paths=[]
 for h in (21,5):
  rng=np.random.default_rng([42,1014,h])
  def simulated():
   n,T,k=24,60,20
   # Random walks sampled at successive opening prices separated by H sessions.
   move=rng.normal(-.5*.01**2*h,.01*np.sqrt(h),(n,T+5,k))
   p=np.exp(move.cumsum(1))
   price=p[:,3:-2]/p[:,:-5]-1
   flow=rng.normal(size=price.shape)
   # Flows in groups of four. One full period of delay.
   av=np.repeat(flow.reshape(n,T,5,4).mean(-1),4,axis=-1)
   x=np.concatenate([price[...,None],rng.normal(size=(n,T,k,3)),av[...,None],(flow-av)[...,None]],axis=-1)
   ret=p[:,5:]/p[:,4:-1]-1
   y=ret-ret.mean(-1,keepdims=True)
   xx,xy=moments(x,y,np.ones_like(y,bool))
   ix=np.arange(22,T)
   values=[]
   for m in (4,6):
    c=fit(xx.cumsum(1)[:,ix-3],xy.cumsum(1)[:,ix-3],m)[0]
    v=predict(x[:,ix],c)
    active=np.take_along_axis(y[:,ix],v.argmax(-1)[...,None],axis=-1)[...,0]
    r=rankdata(v,axis=-1);u=rankdata(ret[:,ix],axis=-1)
    ic=1-6*((r-u)**2).sum(-1)/(k*(k**2-1))
    values.extend([ic.mean(1),active.mean(1)/active.std(1,ddof=1)*np.sqrt(252/h)])
   return np.column_stack(values)
  a=np.vstack([simulated() for _ in range(64)])
  names=['price_ic','price_sharpe','flow_ic','flow_sharpe']
  paths.append(pd.DataFrame(a,columns=names).assign(H=h))
  for j,name in enumerate(names):
   t,p=ttest_1samp(a[:,j],0);rows.append(dict(H=h,key=name,n=len(a),mean=a[:,j].mean(),t=t,p=p))
 df=pd.DataFrame(rows);df['holm']=holm(df.p)
 print(df.to_string(index=False),flush=True)
 df.to_csv(R/'noise.csv',index=False)
 pd.concat(paths).to_parquet(P/'noise.parquet',index=False)
 assert df.holm.min()>=.05
 (R/'preflight.json').write_text(json.dumps(dict(ok=True,sha={str(f):digest(f) for f in ['PIANO.md','noise_m.py','core_m.py',R/'parent.json',R/'noise.csv',R/'replica.txt',R/'parent_manifest.txt']}),indent=2)+'\n')
if __name__=='__main__':run()
