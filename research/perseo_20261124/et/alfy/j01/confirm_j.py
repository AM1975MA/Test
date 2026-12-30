from common_j import *
from scipy.stats import ttest_1samp
def run():
 ready()
 out=[]
 for h in [5,21]:
  n=60;t=np.arange(80)*h+65
  target=t[:,None]+2+np.arange(h)
  assert (target.min(1)>t+1).all() and (target.max(1)==t+h+1).all()
  assert np.unique(target).size==target.size
  for j in range(1100):
   rng=np.random.default_rng(np.random.SeedSequence([42,10,j,h]))
   steps=1+rng.normal(0,.01,(t[-1]+h+2,n))
   nav=steps.cumprod(axis=0)
   y=nav[t]/nav[t-21]-1
   mom=nav[t]/nav[t-63]-1
   r=np.prod(steps[target],axis=1)-1
   np.testing.assert_allclose(r,nav[t+h+1]/nav[t+1]-1,atol=2.e-13,rtol=0)
   k=rng.integers(0,10,(len(t),n))
   pos=j%len(t);u=t[pos]
   alt=steps.copy();alt[u+1:]=1.01
   alt=alt.cumprod(axis=0)
   np.testing.assert_array_equal(y[pos],alt[u]/alt[u-21]-1)
   np.testing.assert_array_equal(mom[pos],alt[u]/alt[u-63]-1)
   assert not np.allclose(r[pos],alt[u+h+1]/alt[u+1]-1)
   x=rankdata(y,axis=1)-(n+1)/2;v=rankdata(r,axis=1)-(n+1)/2
   keys=(k+np.arange(len(t))[:,None]*10).ravel()
   den=n*(n*n-1)/12
   means=lambda a: (np.bincount(keys,weights=a.ravel())/np.maximum(np.bincount(keys),1))[keys].reshape(k.shape)
   between=(means(x)*means(v)).sum(1)/den
   within=((x-means(x))*(v-means(v))).sum(1)/den
   tot=(x*v).sum(1)/den
   np.testing.assert_allclose(between+within,tot,atol=1.e-12)
   gain=(r*(x>20)).sum(1)/10;other=(r*(rankdata(-mom,axis=1)<=10)).sum(1)/10
   oracle=np.partition(r,-10,axis=1)[:,-10:].mean();assert oracle>0
   out.append([h,j,tot.mean(),between.mean(),within.mean(),gain.mean()/gain.std(ddof=1)*np.sqrt(252/h),(gain-other).mean(),oracle])
  print('verified',h,flush=True)
 a=pd.read_parquet(P/'random.parquet')
 d=pd.DataFrame(out,columns=a.columns)
 np.testing.assert_allclose(a.to_numpy(),d[d.seed<100].to_numpy(),atol=1.e-10)
 q=d[d.seed>=100]
 q.to_parquet(P/'confirmation.parquet',index=False)
 rows=[]
 for h,b in q.groupby('H'):
  for k in q.columns[2:-1]:
   t,p=ttest_1samp(b[k],0)
   rows.append([h,k,len(b),b[k].mean(),t,p])
 v=pd.DataFrame(rows,columns=['H','stat','replicas','mean','t','p']);v['holm']=holm(v.p)
 v.to_csv(R/'confirmation.csv',index=False)
 print(v.to_string(index=False),flush=True)
 assert v.holm.min()>.05 and v[v.stat.isin(['ic','sharpe_gross'])].p.min()>.05
 (R/'pass.json').write_text(json.dumps(dict(confirm=digest(R/'confirmation.csv'),script=digest('confirm_j.py'),ok=True),indent=2)+'\n')
def verified():
 ready();q=json.loads((R/'pass.json').read_text())
 assert q['ok'] and q['confirm']==digest(R/'confirmation.csv') and q['script']==digest('confirm_j.py')
if __name__=='__main__':run()
