from core_i import *
from scipy.stats import ttest_1samp
def run():
 for d,gate in [(G,'gate01G'),(H1,'gate01H')]:
  assert all(sha(d/line[66:])==line[:64] for line in (d/'SHA256.txt').read_text().splitlines())
  q=json.loads((d/'results'/(gate+'.json')).read_text())
  assert not q['allow_02'] and not q['allow_03']
 assert json.loads((G/'results/noise_gate.json').read_text())['pass']
 assert pd.read_csv(H1/'results/noise.csv').holm.min()>.05
 assert sha(H1/'results/Alfy_Ordini.csv')==sha('../h01/results/Alfy_Ordini.csv')
 assert len(list(Path('cache').glob('*ncen*.zip')))==31
 assert all(sha(Path('cache')/r.name)==r.sha256 for r in pd.read_csv('../b01/results/ncen.csv').itertuples() if str(r.status)=='200')
 assert sha('results/sec.json')==sha('../b01/results/sec.json')
 # Independent pure random walks. Conditional on known spreads and groups, expected gross difference is zero.
 paths=[]
 for h in [5,21]:
  for seed in range(100):
   rng=np.random.default_rng(np.random.SeedSequence([42,seed,h,9]))
   n=64;l=96
   price=np.cumprod(1+rng.normal(0,.01,(l*h+80,n)),axis=0)
   t=np.arange(l)*h+65
   y=rng.normal(size=(l,n));sec=np.tile(THEMES+['bonds','technology','health','broad'],8)
   vol=rng.uniform(.005,.04,size=(l,n));cl=np.repeat(np.arange(16),4)
   # Generate the actual cluster tree from a trailing window as a separate truncation check.
   c=clusters(price[1:64]/price[:63]-1)
   assert np.array_equal(c,clusters(np.diff(price,axis=0)[:63]/price[:63]))
   r=price[t+1+h]/price[t+1]-1
   sim={k:[] for k in ['original']+ALT[:-1]}
   for j in range(l):
    o=order(y[j],sec,vol[j],cl,y[j])
    for key in sim:
     base=key.startswith('top')
     z=o['original'] if base else o[key];k=int(key[3:]) if base else 10
     mask=(z>0)&(z<=k)
     if mask.sum()==k:sim[key].append(r[j,mask].mean())
   ry=rankdata(y,axis=1)-32.5;rv=rankdata(r,axis=1)-32.5
   ic=(ry*rv).sum()/(ry**2).sum()
   oracle=np.partition(r,-10,axis=1)[:,-10:].mean();assert oracle>0
   for k,a in sim.items():
    a=np.asarray(a);assert len(a)==l
    paths.append([h,seed,k,a.mean()/a.std(ddof=1)*np.sqrt(252/h),(a-r.mean(1)).mean(),ic,oracle])
 z=pd.DataFrame(paths,columns=['H','seed','variant','sharpe','excess','ic','positive_control'])
 z.to_parquet(P/'random.parquet',index=False)
 out=[]
 for (h,k),a in z.groupby(['H','variant']):
  for field in ['sharpe','excess']+(['ic'] if k=='original' else []):
   t,p=ttest_1samp(a[field],0);out.append([h,k,field,a[field].mean(),t,p])
 s=pd.DataFrame(out,columns=['H','variant','measure','mean','t','p']);s['holm']=holm(s.p);s.to_csv(R/'noise.csv',index=False)
 print(len(s),s.p.min(),s.holm.min(),(s.p<.05).sum(),flush=True)
 assert s.holm.min()>.05 and s.p.notna().all()
 (R/'preflight.json').write_text(json.dumps(dict(ok=True,core=sha('core_i.py'),random=sha(R/'noise.csv'),G2=sha(G/'SHA256.txt'),H1=sha(H1/'SHA256.txt'),seed=42,paths=100,tests=len(s),g_checks=24,h_checks=16),indent=2)+'\n')
if __name__=='__main__':run()
