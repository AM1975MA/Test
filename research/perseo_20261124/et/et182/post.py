"""Sensibilità post-selezione. Ultima dimensione della griglia, con SHOCK_DEPTH disattivato."""
from finish import *
from cross import TYPES

def one(job):
 typ,r=job
 pred=predcache(typ,r)
 mats=[]
 for m in M:
  t=path(m,r,typ);z=t.z;ff=signal(t,pred,'C');both=[]
  for cap in (True,False):
   l=[]
   for num,rule in enumerate(GRID):
    if num>=625 and not ff.any():
     l.extend(l[:625]);break
    x=run(t,rule,flip=ff if num>=625 else None,cap=cap,shock=False)['nav'][z.start:]
    l.append([(x[-1]/x[0])**(1/z.y)-1,1-np.min(x/np.maximum.accumulate(x))])
   both.append(l)
  mats.append(both)
 return np.array(mats)
def post():
 setup();loadpred('train','valid')
 R=TRAIN+VALID;arr=[];start=time.time()
 for t in TYPES:
  for m in M:choices(m,t)
  p=W/f'shock_{t}.npy'
  if not p.exists() or os.environ.get('RESUME')!='1':
   a=pool(one,[(t,r) for r in R],8)
   np.save(p,np.stack(a))
  arr.append(np.load(p).reshape(len(R),3,-1,2))
  print(t,round(time.time()-start),flush=True)
 x=np.concatenate(arr,axis=2).reshape(-1,10000,2)
 tab=statsgrid(x,codes());write(tab,'senza_shock_900.csv.gz')
 assert abs(tab.set_index('rule').loc['NO_CLUSTER|0|E0444','med']-pd.read_csv(OUT/'sintesi.csv').query("name=='M_no_shock' and scenario=='base'").med.item())<1.e-10
 print(tab.head().to_string(index=False),flush=True)
 best=tab.iloc[0].rule
 r=replace(interpret(best),shock=False)
 (OUT/'post.json').write_text(json.dumps(dict(code=best,spec=asdict(r)),indent=2)+'\n')
 d=tag(evaluate(R,{'POST':r},True))
 c=d.query("scenario=='base'").set_index(['r','market']).reindex(pd.MultiIndex.from_product([R,M],names=['r','market']))
 np.testing.assert_allclose(c[['cagr','dd']].values,x[:,codes().index(best)],atol=1.e-12,rtol=0.)
 write(d,'post_conti.csv.gz')
 a=pd.read_csv(OUT/'conti.csv.gz');a=a[(a.r>0)&a.name.isin(['UNICA','EXTRA','MAIN','MAX900','M_no_shock'])]
 g=pd.concat([a,d],ignore_index=True);write(summary(g),'post.csv')
 write(summary(g,extra=['split']),'post_split.csv');write(summary(g,extra=['market']),'post_aree.csv')
if __name__=='__main__':post()
