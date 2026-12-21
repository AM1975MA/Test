"""Estensione condizionale predefinita nel documento ESTENSIONE."""
from grid import *
from layers import Recipe,asdict
TYPES=['D','NO_F7','NO_CLUSTER','BOTH']
XSEAL=OUT/'seconda_scelta.json'
def combine():
 # Se U109 è intera, il vincolo di cluster nel ripiego non interviene.
 for m in M:
  a=np.load(W/f'plans_{m}_NO_CLUSTER.npz');b=np.load(W/f'plans_{m}_NO_F7.npz')
  p=a['plan'].copy();mode=a['mode'].copy();ix=a['ix']
  changed=p[:,:,6].astype(bool)
  assert (p[:,:,5][changed]==1).all()
  p[changed]=b['plan'][changed]
  for e,(i,j) in enumerate(zip(ix,np.r_[ix[1:],mode.shape[1]])):
   mode[changed[:,e],i:j]=b['mode'][changed[:,e],i:j]
  np.savez_compressed(W/f'plans_{m}_BOTH.npz',ix=ix,plan=p,mode=mode)
def cell(job):
 typ,r=job
 if typ=='D':pred=DP[r]
 else:
  pred=train((typ,r));np.save(W/f'pred_{typ}_{r}.npy',pred)
 mats=[]
 for m in M:
  t=path(m,r,typ);z=t.z;ff=signal(t,pred,'C');both=[]
  for cap in ([False] if typ=='D' else [True,False]):
   l=[]
   for num,rule in enumerate(GRID):
    if num>=625 and not ff.any():
     l.extend(l[:625]);break
    x=run(t,rule,flip=ff if num>=625 else None,cap=cap)['nav'][z.start:]
    l.append([(x[-1]/x[0])**(1/z.y)-1,1-np.min(x/np.maximum.accumulate(x))])
   both.append(l)
  mats.append(both)
 return np.array(mats)
def codes():
 return [f'{t}|{int(cap)}|{rule}' for t in TYPES for cap in (True,False) for rule in GRID]
def interpret(name):
 t,cap,rule=name.split('|')
 return Recipe(rule.split('+')[0],typ=t,cap=bool(int(cap)),pol='C' if '+' in rule else 'REF')
def joined(stage):
 x=np.load(W/f'grid_{stage}.npz')['X'][:,:,:,:2]
 return np.concatenate([x]+[np.load(W/f'x_{stage}_{t}.npy').reshape(len(x),3,-1,2) for t in TYPES],axis=2)
def part(stage):
 global DP
 if stage=='train':assert not XSEAL.exists();combine()
 else:assert XSEAL.exists()
 setup()
 s=np.load(W/f'grid_{stage}.npz');R=s['R'];DP=dict(zip(R,s['P']))
 start=time.time()
 for t in TYPES:
  if (W/f'x_{stage}_{t}.npy').exists() and os.environ.get("RESUME")=="1":continue
  for m in M:choices(m,t)
  rows=pool(cell,[(t,r) for r in R],8)
  np.save(W/f'x_{stage}_{t}.npy',np.stack(rows))
  print(stage,t,round(time.time()-start),flush=True)
 a=joined(stage);assert a.shape==(len(R),3,10000,2)
 tab=statsgrid(a.reshape(-1,10000,2),codes())
 write(tab,f'incroci_{stage}.csv.gz')
 print(tab.head(4).to_string(index=False),flush=True)
 if stage=='train':
  best=tab.iloc[0].rule
  x=tab.set_index('rule')
  assert abs(x.at['NO_CLUSTER|0|E0444','med']-.2742319434888)<1e-10
  XSEAL.write_text(json.dumps(dict(code=best,spec=asdict(interpret(best)),stats=tab.iloc[0].to_dict(),sha=hashlib.sha256((OUT/'incroci_train.csv.gz').read_bytes()).hexdigest()),indent=2)+'\n')
if __name__=='__main__':part(sys.argv[1])
