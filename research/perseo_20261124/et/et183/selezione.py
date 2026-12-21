"""Calcola le sole scelte sulle 210 composizioni oppure, separatamente, apre la verifica."""
from base183 import *
import ctypes as ct
fn=ct.CDLL(str(W/'mix.so')).grid
fn.argtypes=[ct.c_int]*4+[ct.c_void_p]*4+[ct.c_double,ct.c_void_p]
fn.restype=None
def grid(p,fee=.003,ws=WS):
 assert p.flags.c_contiguous and p.dtype==np.float64 and p.shape[1:]==(3,len(DATES))
 assert ws.dtype==np.float64 and ws.flags.c_contiguous
 z=np.empty((len(p),len(ws),4,2))
 fn(len(p),len(DATES),len(ws),N,p.ctypes.data,ws.ctypes.data,I.ctypes.data,CUT.ctypes.data,fee,z.ctypes.data)
 assert np.isfinite(z).all() and (z[:,:,:,0]>0).all()
 return z
def validate(p,Z,n):
 err=0
 for k in [THIRDS,HALF,0,1441,3330,5150]:
  for j,b in enumerate(CUT):
   c,d=path(p,k,0,b)
   v=Z[:,k,j]
   err=max(err,np.max(abs(c-(v[:,0]**(1/yrs(0,b))-1))),np.max(abs(d-v[:,1])))
 assert err<1e-10
 return err
def select(d,cut):
 rows=[]
 for n in RULES+['ricomposte','insieme']:
  t=d if n=='insieme' else d[d.rule.isin(core)] if n=='ricomposte' else d[d.rule==n]
  for b in BUDGET if cut==3 else [25,100]:
   rows.append(dict(group=n,cut=cut,until=str(DATES[I[CUT[cut]]].date()),**best(t,b)))
 return pd.DataFrame(rows)
def setup(split):
 early=split=='scelta';t0=time.time();guard=O/'congelato.csv'
 assert early!=guard.exists()
 if not early:assert (O/'sigillo.txt').read_text().strip()==hashlib.sha256(guard.read_bytes()).hexdigest()
 rr=TR if early else VA
 scores=[[] for i in range(4)];extra=[];errors=[]
 for n in RULES:
  p=load(n,rr)
  z=grid(p)
  if early:
   np.save(W/f'train_{n}.npy',z[:,:,3,:])
   for i in range(4):scores[i].append(metric(z,n,i))
  else:
   scores[3].append(metric(z,n,3))
   h=np.load(W/f'train_{n}.npy')
   extra.append(metric(np.concatenate([h,z[:,:,3,:]])[:,:,None,:].repeat(4,axis=2),n,3))
  err=validate(p,z,n)
  errors.append([n,len(rr)*24,err])
  print(split,n,round(time.time()-t0,1),err,flush=True)
 save(pd.DataFrame(errors,columns=['regola','controlli','errore_max']),f'motore_{split}.csv')
 if early:
  plans=[]
  for j,h in enumerate(scores):
   d=pd.concat(h,ignore_index=True);plans.append(select(d,j));save(d,'griglia_scelta.csv.gz' if j==3 else f'griglia_{2024+j}.csv.gz')
  picks=pd.concat(plans,ignore_index=True);save(picks,guard.name)
  (O/'sigillo.txt').write_text(hashlib.sha256(guard.read_bytes()).hexdigest()+'\n')
 else:
  d=pd.concat(extra,ignore_index=True);save(d,'griglia_tutti.csv.gz');save(pd.concat(scores[3],ignore_index=True),'griglia_verifica.csv.gz')
  picks=select(d,3);save(picks,'massimi_descrittivi.csv')
 print(picks[(picks.cut==3)&picks.group.isin(['A00','UNICA','B10','S10','insieme'])&picks.budget.isin([25,100])].round(5).to_string(index=False),flush=True)
if __name__=='__main__':setup(sys.argv[1])
