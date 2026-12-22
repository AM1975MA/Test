from base195 import *
import pesi as pp,hashlib
md=pp.md
sys.path.insert(0,str(R/'et193'))
import motore as br
from broker import _Fill
keys=['UNICA','UNICA+O_7','DIN+difese','E0013','F7','DIN+difese']
def execute(m):
 z=md.market(m);q=z.q;first=z.months[24];n=z.n
 z.original=z.book
 q2={**q}
 for k in ['ud1','uneg']:
  q2[k]=q[k].copy();q2[k][:first-1]=0
 z.cap=q['g'].copy();z.cap[:first]=1.
 z.protected=br.br.Broker(q2,q['bm'].item())
 mask=masks(m)
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 plan=np.isin(np.arange(n),z.ix).astype('u1')
 zero=np.zeros(n,np.int32)
 old=np.load(R/f'tmp193/controlli_{m}.npz')['y'];x=np.load(R/f'tmp193/X_{m}.npz')['y']
 ref=np.stack([old[:,0],old[:,5],x,old[:,3],old[:,1],old[:,7]],1)
 p=np.load(R/f'tmp192/piani_{m}.npz');ii=p['ids'];ww=p['w']
 a1=np.load(T/f'pesi_{m}.npz');a2=np.load(T/f'avvisi_{m}.npz')
 hs=a1['hs'];assert np.array_equal(hs,a2['hs'])
 w=a1['w'];alerts=a2['alert']
 ptr=np.empty((len(sectors),91,6),int);Y=np.empty((*ptr.shape,4,81))
 cache={};nav=[];fills=[];sizes=[];azioni=[];checks=[]
 for l,h in enumerate(hs):
  a=pp.loadpair(m,h);md.choices=lambda m,k:a[k]
  for j in range(91):
   u=91*l+j
   t=md.path(m,j,'D');r=md.path(m,j,'NO_CLUSTER')
   r.info[z.test,1]=w[u]
   U=md.run(t,'U0000',output=True);F=md.run(t,'F7',reserve=False,output=True)
   E=md.run(t,'E0013',output=True);X=md.run(r,'E0000',output=True)
   for b,(path,(ids,v),al) in enumerate(zip([t,t,r,t,t,r],[U,U,X,E,F,X],[zero,*alerts[u],zero,zero,zero])):
    if h==0:
     k=[0,0,4,3,1,4][b]
     np.testing.assert_array_equal(ids,ii[j,k],err_msg=names[b])
     np.testing.assert_array_equal(v,ww[j,k],err_msg=names[b])
    assert (ids>=0).all() and (ids<=z.cash).all() and mask[h,j,ids[ids<z.cash]].all()
    key=(j,b,hashlib.sha256(ids.tobytes()+v.tobytes()+al.tobytes()+path.mode.tobytes()).digest())
    if key in cache:
     g=cache[key];ptr[h,j,b]=ptr[g,j,b];Y[h,j,b]=Y[g,j,b];continue
    cache[key]=h;ptr[h,j,b]=len(sizes)//4
    for sc in range(4):
     val,daily,ac,f=br.compute(z,path,keys[b],j+1,ids,v,sc,al,plan,buf,arr)
     checks.append(br.check(z,keys[b],j+1,sc,f,daily,mask[h]))
     Y[h,j,b,sc]=val;nav.append(daily);fills.append(f);sizes.append(len(f));azioni.append(ac.astype(np.int16))
  if h==0:np.testing.assert_array_equal(Y[0],ref)
  print(m,h,len(cache),flush=True)
 for h in set(range(len(sectors)))-set(hs):
  assert np.array_equal(mask[h],mask[0]);ptr[h]=ptr[0];Y[h]=Y[0]
 np.savez_compressed(T/f'conti_{m}.npz',y=Y,hs=hs,pointers=ptr,dates=z.days.to_numpy(),mesi=z.months,ix=z.ix,r=idx)
 np.savez_compressed(T/f'ordini_{m}.npz',nav=np.stack(nav).reshape(-1,4,n),sizes=np.array(sizes).reshape(-1,4),fills=np.concatenate(fills),azioni=np.stack(azioni).reshape(-1,4,n),check=checks)
 print(m,'ok',len(sizes),sum(sizes),flush=True)
if __name__=='__main__':
 br.load6()
 with pp.mp.get_context('fork').Pool(3) as pool:pool.map(execute,areas)
