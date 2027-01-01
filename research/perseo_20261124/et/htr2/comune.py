from pathlib import Path
import numpy as np,pandas as pd,io,zipfile,ctypes,sys,hashlib
from motore import engine
P=Path('privati');H=Path('../ht');out=Path('out')
G=zipfile.ZipFile('../verify/ETF/Perseo_G7_archivio.zip')
groups=['FULL']+[f'{i:02}{j}' for i in range(1,16) for j in 'AB']
scens={'c1':(1,.1,.0015,.001),'c2':(2,.1,.0015,.001),'s1':(1,.01,.003,.005),'s2':(2,.01,.003,.005)}
def load(x,keys=None):
 with np.load(x) as a:return {k:a[k] for k in (keys or a.files)}
def gload(m,g,n,keys=None):return load(io.BytesIO(G.read(f'g7priv/{m}_{g}_{n}.npz')),keys)
def f(x):return np.ascontiguousarray(x,dtype=float)
def active(y):return (np.isfinite(y)&(y>0))
def capacities(e,fr,kind,med):
 av=np.where(e['ok']&active(e['vol'])&active(med),np.floor(fr*np.minimum(med,e['vol'])),0)
 r=pd.DataFrame(av).rolling(5).sum().rolling(56).quantile(.10,interpolation='lower').shift().fillna(0.).to_numpy()
 assert (r[:60]==0).all()
 return f(r)
def area(m,new):
 e=load(H/'sim8/TR_mercato.npz' if m=='TR' else P/f'{m}_mercato.npz')
 n,N=e['op'].shape
 aa=[np.ascontiguousarray(e[k],np.uint8 if k=='ok' else float) for k in ('op','lo','pc','ok','conf','med','div','vol','gap','ud1','uneg','recovery','cooldown_rule')]
 assert all(x.shape==(n,N) for x in aa[:4]+aa[5:9]) and aa[4].shape==(n-2,N) and all(x.shape==(n,) for x in aa[9:])
 for i,k in enumerate(('op','lo','pc','ok','conf','med','div','vol','gap','ud1','uneg','recovery','cooldown_rule')):e[k]=aa[i]
 e.update(inputs=aa,n=n,N=N,m=m,ref=load(H/f'ricalcolo/{m}_piani.npz',[g+'_'+k for g in groups for k in ['mode','cap','shock','br']]),caps={})
 if new:
  if m=='TR':
   with np.load(H/'work/conto_TR/barre.npz') as z:
    o,l,h,c,v,div,sp,obs=np.moveaxis(z['raw'],2,0)
    valid=(obs==1)&(v>0)&(l>0)&(h>=l)&(c>0)&(o>0)&(o<=h+1e-6)&(o>=l-1e-6)
    vol=np.where(valid,v,0)
    e['W']=f(z['med']);np.testing.assert_equal(e['W'][20:],e['med'][20:])
   del o,l,h,c,v,div,sp,obs,valid
   hist=pd.DataFrame(vol).rolling(20)
   np.testing.assert_equal(hist.median().shift().to_numpy(),e['med'])
   e['Q']=f(hist.quantile(.25).shift().to_numpy())
  else:
   z=load(H/f'base109/{m}.npz',['volume','dates'])
   ix=pd.DatetimeIndex(z['dates']).get_indexer(e['days'])
   hist=pd.DataFrame(z['volume']).fillna(0).rolling(20)
   np.testing.assert_equal(hist.median().shift().to_numpy()[ix],e['med'])
   e['Q']=f(hist.quantile(.25).shift().to_numpy()[ix])
  for fr in [.10,.01]:
   for k in ['med','Q']:e['caps'][fr,k]=capacities(e,fr,k,e[k])
 return e
def state(e,g):
 m=e['m'];r=e['ref'];n,N=e['n'],e['N']
 z=gload(m,g,'piani')
 with np.load(H/f'work/W31/privato/distanze/{g}_I.npz') as h:
  b=h[m][:,:N]
 dist=f(np.where(r[g+'_br'][:,None],b,.055))
 e['vars']={}
 for model in ['Z','I150']:
  w=[np.ascontiguousarray(t,'i' if i==0 else float) for i,t in enumerate([z[model+'j'],z[model+'w'],r[g+'_mode'],dist,r[g+'_cap'],r[g+'_shock'],z[model+'q']])]
  assert [x.shape for x in w]==[(n,2),(n,2),(n,),(n,N),(n,),(n,),(n,2)]
  e['vars'][model]=w
 return gload(m,g,'libro',[s+i+t for s in scens for i in ['Z','I150'] for t in ('','o')])
def run(e,model,sc,case='G7',spread=0.,arr=None):
 lag,fr,cost,slip=scens[sc];n,N=e['n'],e['N'];aa=(e['inputs'] if arr is None else arr).copy()
 pick='Q' if 'Q' in case else ('W' if case=='W' else 'med');aa[5]=e[pick]
 cap=e['caps'][fr,pick].ctypes.data if 'P' in case else None
 y=np.zeros(n);od=np.empty((n*16,6));cnt=np.empty(1+64*n*10);cnt[0]=0
 t=engine(n,N,int(e['bm']),lag,fr,cost,slip,.01,int('D' in case),spread,cap,*[v.ctypes.data for v in aa+e['vars'][model]+[y,od,cnt]])
 assert t>0 and t<n*16 and np.min(y)>0
 tr=cnt[1:1+10*int(cnt[0])].reshape(-1,10)
 return y,od[:t].copy(),tr.copy()
def exact(y,o,db,s):
 exp=db[s+'o']
 if exp.dtype.names:exp=np.stack([exp[a] for a in exp.dtype.names],axis=1)
 np.testing.assert_array_equal(o,exp)
 err=np.max(abs(y-db[s]));assert err<=2.e-8,err
 return err
def audit(e,o,y):
 # Ricostruzione delle quote in modo sparso per data e codice.
 n=e['n'];k=o[:,0].astype(int);j=o[:,1].astype(int)
 q=o[:,2];cost=q*o[:,3]+o[:,4]
 cash=1e4-np.r_[0,np.bincount(k,weights=cost,minlength=n).cumsum()[:-1]]
 assert cash.min()>-1e-6 and np.all(q==np.rint(q)) and np.all(np.diff(k)>=0)
 order=np.lexsort((np.arange(len(k)),k,j));js=j[order];ks=k[order]
 end=np.r_[np.flatnonzero(js[1:]!=js[:-1])+1,len(js)]
 cs=np.cumsum(q[order]);level=cs-np.repeat(np.r_[0,cs[end[:-1]-1]],np.diff(np.r_[0,end]))
 assert level.min()>=0
 stop=np.r_[ks[1:]+1,n];stop[end-1]=n;start=ks+1
 mask=(level>0)&(stop>start)
 span=(stop-start)[mask];s=np.repeat(start[mask]-np.r_[0,span.cumsum()[:-1]],span)+np.arange(span.sum());t=np.repeat(js[mask],span);lot=np.repeat(level[mask],span)
 rights=np.bincount(s,weights=lot*e['div'][s,t],minlength=n).cumsum()
 val=np.bincount(s,weights=lot*e['op'][s,t],minlength=n)
 err=np.max(abs(cash+rights+val-y));assert err<1.e-7,err
 return cash,rights,val,s,t,lot,err
