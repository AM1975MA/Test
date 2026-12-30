from common_j import *
from scipy.stats import ttest_1samp
def run():
 assert '20 passed' in (R/'replica.txt').read_text()
 assert all(digest(ROOT/l[66:])==l[:64] for l in (ROOT/'SHA256.txt').read_text().splitlines())
 assert not json.loads((ROOT/'results/gate01I.json').read_text())['allow_02']
 rows=[]
 for h in [5,21]:
  for j in range(100):
   rng=np.random.default_rng(np.random.SeedSequence([42,10,j,h]))
   n=60;t=np.arange(80)*h+65
   nav=np.cumprod(1+rng.normal(0,.01,(t[-1]+h+2,n)),axis=0)
   y=nav[t]/nav[t-21]-1
   mom=nav[t]/nav[t-63]-1
   r=nav[t+1+h]/nav[t+1]-1
   k=rng.integers(0,10,(len(t),n))
   de=np.array([decompose(a,b,c) for a,b,c in zip(y,r,k)])
   np.testing.assert_allclose(de[:,0],de[:,1]+de[:,2],atol=1.e-12)
   top=rankdata(-y,axis=1)<=10;alt=rankdata(-mom,axis=1)<=10
   gain=(r*top).sum(1)/10;other=(r*alt).sum(1)/10
   x=top[:-1]*(1+r[:-1]);w=top[1:].astype(float)
   sell,buy=cross(x,w)
   np.testing.assert_allclose(sell+buy,abs(x-w),atol=1e-12)
   oracle=np.partition(r,-10,axis=1)[:,-10:].mean();assert oracle>0
   rows.append([h,j,*de.mean(0),gain.mean()/gain.std(ddof=1)*np.sqrt(252/h),(gain-other).mean(),oracle])
 d=pd.DataFrame(rows,columns=['H','seed','ic','between','within','sharpe_gross','vs_mom','oracle'])
 out=[]
 for h,b in d.groupby('H'):
  for k in d.columns[2:-1]:
   t,p=ttest_1samp(b[k],0)
   out.append([h,k,b[k].mean(),t,p])
 v=pd.DataFrame(out,columns=['H','stat','mean','t','p']);v['holm']=holm(v.p)
 d.to_parquet(P/'random.parquet',index=False)
 v.to_csv(R/'random.csv',index=False)
 print(v.to_string(index=False))
 assert v.holm.min()>.05 and v.p.notna().all()
 (R/'preflight.json').write_text(json.dumps(dict(ok=True,engine=digest('common_j.py'),null=digest(R/'random.csv'),parent=digest(ROOT/'SHA256.txt'),seed=42,paths=100,checks=len(v)),indent=2)+'\n')
if __name__=='__main__':run()
