"""Diagnosi successiva con lo stesso motore e le stesse verifiche di conto.py."""
from pathlib import Path
import numpy as np,pandas as pd,sys,ctypes as ct,subprocess
from types import SimpleNamespace as NS
D=Path(__file__).resolve().parent;R=D.parent;T=R/'tmp205';O=D/'out'
T.mkdir(exist_ok=True);O.mkdir(exist_ok=True)
sys.path.insert(0,str(R/'et193'))
import motore as br
from broker import _Fill
models=['UNICA','UO','X','F7','C']
keys=['UNICA','UNICA+O_7','DIN+difese','F7','DIN+difese']
scenarios=['base','costo','ritardo','congiunto']
def main():
 nominal=True
 subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared',str(T/'motore.cpp'),'-o',str(T/'aprile.so')],check=True)
 fn=ct.CDLL(str(T/'aprile.so')).run_et196
 i,p,d=ct.c_int,ct.c_void_p,ct.c_double
 fn.argtypes=list(br.br._load().argtypes)+[p,p,p,i,d,i,d,d,d,d,p,p,p,p,p];fn.restype=i
 a=np.load(T/'piani_TR.npz');P={k:a[k] for k in a.files}
 # Due copie della sola V, cambiando il rilevatore nelle date definite.
 sel=np.r_[182:273,182:273]
 C=P['sensore'][273:364].copy()
 for label in ('ids','w','mode','alert','r','sensore'):P[label]=P[label][sel]
 o=np.load(R/'tmp/prices_TR.npz');q={k:np.ascontiguousarray(o[k]) for k in o.files if k not in ('calendar','close','UH','SA','sig')}
 q['risk_mode']=q['risk_mode'].astype(np.uint8)
 days=pd.DatetimeIndex(q['dates']);n=len(days);ix=P['ix'];months=P['mesi'];first=months[24]
 z=NS(m='TR',days=days,q=q,cash=len(q['tickers'])-2,n=n,start=months[0],months=months,ix=ix,
      y=(days[-1]-days[months[0]]).days/365.2425,fixed=np.full((n,2),.055),nocap=np.ones(n))
 dates=pd.to_datetime(['2025-04-04','2025-04-08','2025-04-10'])
 april=days.isin(dates);assert april.sum()==3
 P['sensore'][:91,april]=C[:,april]
 P['sensore'][91:,~april]=C[:,~april]
 limits=None
 if nominal:
  a=np.load(R/'tmp205/olc.npz');cols=a['ids'];r=a['raw']
  op,low,high,close,volume,div,split,obs=np.moveaxis(r,2,0)
  valid=(obs==1)&(volume>0)&(low>0)&(high>=low)&(close>0)&(op>0)&(op<=high+1e-6)&(op>=low-1e-6)
  pc=pd.DataFrame(np.where(valid,close,np.nan)).ffill().shift().to_numpy()
  ok=q['observed'][:,cols]&valid&(pc>0)
  mark=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
  for k,vv in [('O',mark),('PC',np.where(pc>0,pc,mark)),('L',low),('observed',ok),('low_observed',ok)]:q[k][:,cols]=vv
  hist=pd.DataFrame(np.where(valid,volume,0)).rolling(20).median().shift().fillna(0).to_numpy()
  threshold=np.zeros(q['O'].shape);threshold[:,cols]=.05*hist
  tight=np.zeros(q['O'].shape);tight[:,cols]=np.floor(.01*hist)
  capvol=np.zeros(q['O'].shape);capvol[:,cols]=np.floor(.05*hist)
  location=np.full(len(q['tickers']),-1,int);location[cols]=np.arange(len(cols))
  richiesti=np.unique(P['ids'][:,[0,4],first:])
  assert (location[richiesti[richiesti<z.cash]]>=0).all()
  div=np.nan_to_num(div)
  print('dividendi',np.sum(div[first:]>0),flush=True)
 z.original=br.br.Broker(q,q['bm'].item());q2={**q}
 for k in ['ud1','uneg']:
  q2[k]=q[k].copy();q2[k][:first-1]=0
 z.cap=q['g'].copy();z.cap[:first]=1.
 z.protected=br.br.Broker(q2,q['bm'].item())
 if nominal:
  # Le condizioni relative D2 restano invariate. Lo sblocco confronta due livelli entrambi in euro.
  for book in [z.original,z.protected]:
   confirm=book._buffers[2]
   confirm[:,cols]=np.where(np.isfinite(confirm[:,cols]),close,np.nan)
 mask=np.vstack((np.ones(z.cash,bool),np.load(R/'tmp/mask_TR.npy')))[P['r']]
 log=[]
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 plan=np.isin(np.arange(n),ix).astype('u1');zero=np.zeros(n,np.int32)
 old=np.load(R/'tmp193/controlli_TR.npz')['y'];x=np.load(R/'tmp193/X_TR.npz')
 ref=np.stack([old[:,0],old[:,5],x['y'],old[:,1],old[:,7]],1)
 def run(j,b,s,start,capital=10000,whole=True,ticket=1,margin=.05,cost=None,slip=None,omit=None):
  u=j;k=4;ids=P['ids'][u,k];w=P['w'][u,k];t=NS(z=z,mode=P['mode'][u,k])
  al=P['alert'][u,1]
  if omit is not None:al=al.copy();al[omit]=0
  dist,cap,shock=br.inputs(z,t,keys[2])
  out=np.zeros((4,n));cnt=np.zeros((3,n),np.int32)
  ac=np.zeros(n,np.int32);diag=np.zeros((n,3+2*5))
  stride=[u//dist.itemsize for u in dist.strides]
  if cost==None:cost=30 if s%2 else 15
  if slip==None:slip=20 if s==3 else 10
  sub=0
  nt=fn(z.book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*stride,dist.shape[1]==2,dist.itemsize==4,cap.ctypes.data,s,1,int(shock),out.ctypes.data,cnt.ctypes.data,buf,al.ctypes.data,plan.ctypes.data,ac.ctypes.data,start,capital,whole,ticket,margin,cost/10000,slip/10000,diag.ctypes.data,None if limits is None else limits.ctypes.data,None if name=='L' else threshold.ctypes.data,P["sensore"][j].ctypes.data,flags[j,s].ctypes.data)
  cuts=np.nonzero(diag[:,3:].reshape(n,2,5)[:,:,0])
  total=0.
  for k0,slot in zip(*cuts):
   x,old,qty,px,lim=diag[k0,3+slot*5:8+slot*5]
   total+=(qty-lim)*px
   log.append([name,j,b,s,k0,int(x)-1,old,qty,px,lim])
  assert len(cuts[0])==diag[:,1].sum() if limits is not None else not len(cuts[0])
  assert 0<nt<=len(arr) and nt==cnt[0].sum() and np.all(out[0,start:]>0),(j,b,s,nt)
  f=np.empty(nt,dtype=br.D8)
  for col in f.dtype.names:f[col]=arr['quantity' if col=='qty' else col][:nt]
  dd=f['day'].astype(int);ii=f['id'].astype(int);qty=f['qty'];vol=f['price']*qty
  assert q['observed'][dd,ii].all() and dd.min()>=start
  if whole:assert np.max(abs(qty-np.rint(qty)))<1e-8
  extra=np.where((qty < -threshold[dd,ii]-1e-7)&(name=='P'),.005,0.)
  assert np.max(abs(f['fee']-ticket-abs(vol)*(cost/10000+extra)))<1e-8
  cash=capital-np.cumsum(vol+f['fee'])
  if whole:assert cash.min()>-1e-6 and np.min(cash[qty>0]-margin*vol[qty>0])>-1e-6
  c=capital-np.bincount(dd,vol+f['fee'],minlength=n).cumsum()
  assert c.min()>-1e-6
  uni,inv=np.unique(ii,return_inverse=True)
  ht=np.zeros((n,len(uni)));np.add.at(ht,(dd,inv),qty);np.cumsum(ht,axis=0,out=ht)
  r=c[:-1]+(ht[:-1]*q['O'][1:,uni]).sum(1)
  er=np.max(abs(r[start:]-out[0,start+1:]))
  assert ht.min()>-1e-7 and er<2e-6,(j,b,s,er)
  v=out[0];info=[cnt[0].sum(),cnt[1].sum(),cnt[2].sum(),f['fee'].sum(),np.count_nonzero(ac),np.count_nonzero(cnt[0]),np.mean(c[start:-1]/v[start:-1]),*diag[:,:3].sum(0),er,total,sub]
  return v,ac,f,info,dict(nav=v,fees=out[1],turnover=out[2],exposure=out[3],orders=cnt[0],stops=cnt[1],reentry=cnt[2])
 rows=[];extra_log=[]
 for name in ['L','P']:
  original=tight if name=='P' else capvol
  allow=np.load(T/'lista_TR.npz')['mask']
  gated=np.zeros_like(original)
  flags=np.zeros((182,4,n),np.uint8)
  v=np.empty((len(P['ids']),1,4,n));credit=np.zeros_like(v);ac=np.empty_like(v,dtype=np.int16);f=[];sizes=[];di=[]
  for j,b,s in np.ndindex(v.shape[:3]):
   if j%91==0 and b==s==0:
    gated[:,:-2]=np.where(allow[j//91],original[:,:-2],0.)
    limits=gated
   V,A,F,I,_=run(j,b,s,first)
   k=F['day'].astype(int);id0=F['id'].astype(int);l=location[id0];qty=F['qty'];assert (l>=0).all()
   if limits is not None:assert (qty<=limits[k,id0]+1e-7).all()
   u,inv=np.unique(l,return_inverse=True)
   shares=np.zeros((n,len(u)));np.add.at(shares,(k,inv),np.rint(qty))
   credit[j,b,s,1:]=np.cumsum((shares.cumsum(0)[:-1]*div[1:,u]).sum(1))
   v[j,b,s]=V+credit[j,b,s];ac[j,b,s]=A;f.append(F);sizes.append(len(F));di.append(I)
  ref=np.load(T/(name+'.npz'));base=ref['shock'][182:364].reshape(2,91,4,n)
  full=ref['nav'][182:364,0].reshape(2,91,4,n)
  nav=v[:,0].reshape(2,91,4,n)
  for s in range(4):
   hit=np.roll(april,s//2)
   for i,lab in enumerate(['soloAprile','esclusoAprile']):
    use=hit if i==0 else ~hit
    want=np.where(use,base[1,:,s],base[0,:,s])
    np.testing.assert_array_equal(want,flags.reshape(2,91,4,n)[i,:,s])
    for j,key in enumerate(['V','S']):
     same=(want==base[j,:,s]).all(1)
     np.testing.assert_array_equal(nav[i,same,s],full[j,same,s])
     def metrics(x):
      x=x[:,first:]
      return (x[:,-1]/x[:,0])**(365.2425/(days[-1]-days[first]).days)-1,1-np.min(x/np.maximum.accumulate(x,axis=1),axis=1)
     g,dd=metrics(nav[i,:,s]);g0,dd0=metrics(full[j,:,s])
     dg=g-g0;dr=dd-dd0
     rows.append([name,scenarios[s],lab,key,want[:90].sum(),dg[90],dr[90],np.median(dg[:90]),np.median(dr[:90]),sum(dg[:90]>1e-12),sum(dr[:90]<-1e-12),sum((dr[:90]<-1e-12)&(dg[:90]>1e-12))])
  np.savez_compressed(T/('aprile_'+name+'.npz'),nav=v,shock=flags,credit=credit,azioni=ac,fills=np.concatenate(f),sizes=np.array(sizes).reshape(v.shape[:3]),dates=q['dates'],mesi=months,start=first,info=np.array(di).reshape(*v.shape[:3],-1),r=P['r'],models=['X'])
  print(name,sum(sizes),len(log),flush=True)
 pd.DataFrame(rows,columns='conto scenario variante controllo shockPanieri catalogo calo mediana medCalo migliori menoCalo entrambi'.split()).to_csv(O/'aprile.csv',index=False,float_format='%.12g')
 pd.DataFrame(log,columns='caso j b s seduta id esistenti richiesti prezzo limite'.split()).to_csv(T/'tagli_aprile.csv',index=False)
if __name__=='__main__':main()
