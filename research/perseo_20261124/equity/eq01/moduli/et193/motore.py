"""Funzioni ET182, ET185, ET186 ed ET188, con attivazione delle due difese di C dal 2024."""
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np,pandas as pd
from broker import _Fill
D=Path(__file__).resolve().parent
T=D.parent/'tmp193'
O=D/'out'
O.mkdir(exist_ok=True)
SC=['base','cost','lag','joint']
L=['UNICA','F7','E14','E0013','DIN','UNICA+O_7','DIN+O_7','DIN+difese','E0013+vol']
recipes={k:NS(brake=k.split('+')[0] not in ['UNICA','F7']) for k in L}
def inputs(z,t,key):
 q=z.q
 if key=='DIN+difese':
  z.book=z.protected
  z.book._buffers[5][:]=t.mode
  return q['dist'],z.cap,True
 z.book=z.original
 z.book._buffers[5][:]=t.mode
 d=q['dist'] if recipes[key].brake else z.fixed
 if key.startswith('DIN'): return d,z.nocap,False
 return d,q['g7'] if key=='F7' else q['g'],True
import broker as br,ctypes as ct,subprocess
from functools import lru_cache
@lru_cache(None)
def load6():
 src=D/'lettura.cpp'
 import tempfile
 old=br._load()
 with tempfile.TemporaryDirectory(dir=T) as tmp:
  path=tmp+'/lettura186.so'
  subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared',str(src),'-o',path],check=True)
  fn=ct.CDLL(path).run_et186
 assert ct.cast(fn,ct.c_void_p).value!=ct.cast(old,ct.c_void_p).value
 fn.argtypes=list(br._load().argtypes)+[ct.c_void_p]*3;fn.restype=ct.c_int
 return fn
def metr(t,x):
 z=t.z;v=x['nav'][z.start:];sl=slice(z.start,-1)
 return [(v[-1]/v[0])**(1/z.y)-1,1-np.min(v/np.maximum.accumulate(v)),x['orders'][sl].sum(),x['stops'][sl].sum(),x['fees'][sl].sum(),x['turnover'][sl].sum()/z.y,x['reentry'][sl].sum(),v[0],v[-1]]
def metrics(t,x,raw):
 z=t.z;n=x['nav'];m=z.months;start=m[24];v=n[start:];sl=slice(start,-1)
 y=(z.days[-1]-z.days[start]).days/365.2425
 def dd(b):return 1.-np.min(b/np.maximum.accumulate(b))
 if raw:return [(v[-1]/v[0])**(1/y)-1,dd(v),(n[-1]/n[z.start])**(1/z.y)-1]
 return [*metr(t,x),(v[-1]/v[0])**(1/y)-1,dd(v),x['orders'][sl].sum(),x['turnover'][sl].sum()/y,x['fees'][sl].sum(),x['stops'][sl].sum(),dd(n[start:m[34]+1]),dd(n[start:m[46]+1]),*np.diff(np.log(n[m]))]
D8=np.dtype([('day','<u2'),('id','<u2'),('qty','<f8'),('price','<f8'),('fee','<f8'),('stop','u1')])
def compute(z,t,key,r,ids,w,sc,alert,plan,buf,arr):
 dist,cap,shock=inputs(z,t,key)
 d=z.n;out=np.zeros((4,d));cnt=np.zeros((3,d),np.int32)
 ac=np.zeros(d,np.int32)
 stride=[s//dist.itemsize for s in dist.strides]
 assert w.flags.c_contiguous and ids.flags.c_contiguous and alert.dtype==np.int32 and plan.dtype==np.uint8
 nt=load6()(z.book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*stride,dist.shape[1]==2,dist.itemsize==4,cap.ctypes.data,sc,1,int(shock),out.ctypes.data,cnt.ctypes.data,buf,alert.ctypes.data,plan.ctypes.data,ac.ctypes.data)
 assert 0<nt<=len(arr) and nt==cnt[0].sum() and np.all(out[0]>0)
 x=dict(nav=out[0],fees=out[1],turnover=out[2],exposure=out[3],orders=cnt[0],stops=cnt[1],reentry=cnt[2])
 jj=np.flatnonzero(ac);orig=jj-sc//2
 assert (np.diff(jj)>=20).all() and (ac[jj]==alert[orig]).all() and not plan[orig].any() and np.all(orig>=z.months[24])
 vals=metrics(t,x,False)+[len(jj),np.count_nonzero(ac<0),np.count_nonzero(ac>0),len(jj),(x['orders'][jj]>0).sum(),np.count_nonzero(alert)]
 f=np.empty(nt,dtype=D8)
 for s in f.dtype.names:f[s]=arr['quantity' if s=='qty' else s][:nt]
 return vals,out[0],ac,f
def check(z,key,r,sc,f,nav,mask):
 q=z.q;d=z.n;i=f['day'].astype(int);j=f['id'].astype(int);vol=f['qty']*f['price']
 assert q['observed'][i,j].all() and (not r or mask[r-1,j].all())
 erfee=np.max(abs(f['fee']-1-abs(vol)*(.003 if sc%2 else .0015)))
 op=q['O'][i,j].copy();st=f['stop']>0;ii=i[st];jj=j[st]
 ds=q['dist'][ii-sc//2,jj].astype(float) if recipes[key].brake else .055
 op[st]=np.minimum(op[st],q['PC'][ii,jj]*(1-ds))*(.999 if sc==3 else 1.)
 erpx=np.max(abs(f['price']-op)/op)
 money=10000-np.bincount(i,vol+f['fee'],minlength=d).cumsum()
 unique,back=np.unique(j,return_inverse=True)
 ht=np.zeros((d,len(unique)));np.add.at(ht,(i,back),f['qty']);np.cumsum(ht,axis=0,out=ht)
 chk=money[:-1]+(ht[:-1]*q['O'][1:,unique]).sum(axis=1)
 err=np.max(abs(nav[1:]-chk))
 assert err<1.e-6 and erfee<1.e-8 and erpx<1.e-10 and money.min()>-1.e-6 and ht.min()>-1.e-6
 return np.array([len(f),err,erfee,erpx,money.min(),ht.min()])
