"""Controlli D2 su tre aree. Stessa simulazione a quote frazionarie di ET195."""
import sys
sys.path.insert(0,'et203')
from pesi import *
import ctypes as ct,subprocess
T=R/'tmp205'
from types import SimpleNamespace
import hashlib
sys.path.insert(0,str(R/'et193'))
import motore as br
from broker import _Fill
keys=['UNICA','UNICA+O_7','DIN+difese']
def execute(m):
 mask202=np.load(T/f'lista_{m}.npz')['mask'].astype('u1')
 fn=ct.CDLL(str(T/'lettura.so')).run_et186
 fn.argtypes=list(br.load6().argtypes)+[ct.c_void_p]*3;fn.restype=ct.c_int
 def call(*args):return fn(*args,mask202[j//91].ctypes.data,None if j<273 else sen[j].ctypes.data,flags[j,sc].ctypes.data)
 br.load6=lambda:call
 z=md.market(m);q=z.q;first=z.months[24];n=z.n
 z.original=z.book
 q2={**q}
 for k in ['ud1','uneg']:
  q2[k]=q[k].copy();q2[k][:first-1]=0
 z.cap=q['g'].copy();z.cap[:first]=1.
 z.protected=br.br.Broker(q2,q['bm'].item())
 mask=masks(m)[0]
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 plan=np.isin(np.arange(n),z.ix).astype('u1')
 zero=np.zeros(n,np.int32)
 old=np.load(R/f'tmp193/controlli_{m}.npz')['y'];x=np.load(R/f'tmp193/X_{m}.npz')['y']
 ref=np.stack([old[:,0],old[:,5],x],1)
 p=np.load(T/f'piani_{m}.npz');ii=p['ids'];ww=p['w'];alerts=p['alert'];rm=p['mode']
 flags=np.zeros((455,4,n),np.uint8);sen=np.ascontiguousarray(p['sensore'])
 ptr=np.empty((455,1),int);Y=np.empty((455,1,4,81))
 cache={};nav=[];fills=[];sizes=[];azioni=[];checks=[]
 for j in range(len(ptr)):
  for b,k in enumerate([4]):
   u=j;ids=ii[u,k];v=ww[u,k];al=alerts[u,1]
   path=SimpleNamespace(z=z,mode=rm[u,k])
   assert (ids>=0).all() and (ids<=z.cash).all() and mask[j%91,ids[ids<z.cash]].all()
   key=(j,b,hashlib.sha256(ids.tobytes()+v.tobytes()+al.tobytes()+path.mode.tobytes()).digest())
   if key in cache:
    g=cache[key];ptr[j,b]=ptr[g,b];Y[j,b]=Y[g,b];continue
   cache[key]=j;ptr[j,b]=len(sizes)//4
   for sc in range(4):
    val,daily,ac,f=br.compute(z,path,keys[2],j%91+1,ids,v,sc,al,plan,buf,arr)
    checks.append(br.check(z,keys[2],j%91+1,sc,f,daily,mask))
    buy=f[f["qty"]>0];assert mask202[j//91,buy["day"].astype(int),buy["id"].astype(int)].all()
    Y[j,b,sc]=val;nav.append(daily);fills.append(f);sizes.append(len(f));azioni.append(ac.astype(np.int16))
 np.testing.assert_array_equal(Y[:273,0],np.load(R/f'tmp204/D2_{m}.npz')['y'][np.arange(273),0])
 np.savez_compressed(T/f'D2_{m}.npz',y=Y,shock=flags,pointers=ptr,dates=z.days.to_numpy(),mesi=z.months,ix=z.ix,r=p['r'],nav=np.stack(nav).reshape(-1,4,n),sizes=np.array(sizes).reshape(-1,4),fills=np.concatenate(fills),azioni=np.stack(azioni).reshape(-1,4,n),check=checks)
 print(m,'ok',len(sizes),sum(sizes),flush=True)
if __name__=='__main__':
 subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared','tmp205/lettura.cpp','-o','tmp205/lettura.so'],check=True)
 br.load6()
 with mp.get_context('fork').Pool(3) as pool:pool.map(execute,['TR','EU','USA'])
