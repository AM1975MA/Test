from pathlib import Path
import numpy as np,pandas as pd,sys,ctypes as ct,subprocess
from types import SimpleNamespace as NS
D=Path(__file__).resolve().parent;R=D.parent;T=R/'tmp196';O=D/'out'
T.mkdir(exist_ok=True);O.mkdir(exist_ok=True)
sys.path.insert(0,str(R/'et193'))
import motore as br
from broker import _Fill
models=['UNICA','UO','X','F7','C']
keys=['UNICA','UNICA+O_7','DIN+difese','F7','DIN+difese']
scenarios=['base','costo','ritardo','congiunto']
def main(nominal=False):
 subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared',str(D/'motore.cpp'),'-o',str(T/'motore.so')],check=True)
 fn=ct.CDLL(str(T/'motore.so')).run_et196
 i,p,d=ct.c_int,ct.c_void_p,ct.c_double
 fn.argtypes=list(br.br._load().argtypes)+[p,p,p,i,d,i,d,d,d,d,p,p];fn.restype=i
 a=np.load(R/'tmp192/piani_TR.npz');P={k:a[k] for k in a.files}
 o=np.load(R/'tmp/prices_TR.npz');q={k:np.ascontiguousarray(o[k]) for k in o.files if k not in ('calendar','close','UH','SA','sig')}
 q['risk_mode']=q['risk_mode'].astype(np.uint8)
 days=pd.DatetimeIndex(q['dates']);n=len(days);ix=P['ix'];months=P['mesi'];first=months[24]
 z=NS(m='TR',days=days,q=q,cash=len(q['tickers'])-2,n=n,start=months[0],months=months,ix=ix,
      y=(days[-1]-days[months[0]]).days/365.2425,fixed=np.full((n,2),.055),nocap=np.ones(n))
 limits=None
 if nominal:
  a=np.load(T/'olc.npz');cols=a['ids'];r=a['raw']
  op,low,high,close,volume,div,split,obs=np.moveaxis(r,2,0)
  valid=(obs==1)&(volume>0)&(low>0)&(high>=low)&(close>0)&(op>0)&(op<=high+1e-6)&(op>=low-1e-6)
  pc=pd.DataFrame(np.where(valid,close,np.nan)).ffill().shift().to_numpy()
  ok=q['observed'][:,cols]&valid&(pc>0)
  mark=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
  for k,vv in [('O',mark),('PC',np.where(pc>0,pc,mark)),('L',low),('observed',ok),('low_observed',ok)]:q[k][:,cols]=vv
  hist=pd.DataFrame(np.where(valid,volume,0)).rolling(20).median().shift().fillna(0).to_numpy()
  capvol=np.zeros(q['O'].shape);capvol[:,cols]=np.floor(.05*hist)
  location=np.full(len(q['tickers']),-1,int);location[cols]=np.arange(len(cols))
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
 assert P['r'].tolist()==np.r_[71:101,171:201,271:301,0].tolist()
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 plan=np.isin(np.arange(n),ix).astype('u1');zero=np.zeros(n,np.int32)
 old=np.load(R/'tmp193/controlli_TR.npz')['y'];x=np.load(R/'tmp193/X_TR.npz')
 ref=np.stack([old[:,0],old[:,5],x['y'],old[:,1],old[:,7]],1)
 def run(j,b,s,start,capital=10000,whole=True,ticket=1,margin=.05,cost=None,slip=None,omit=None):
  k=[0,0,4,1,4][b];ids=P['ids'][j,k];w=P['w'][j,k];t=NS(z=z,mode=P['mode'][j,k])
  al=P['alert'][j,b-1] if b in [1,2] else zero
  if omit is not None:al=al.copy();al[omit]=0
  dist,cap,shock=br.inputs(z,t,keys[b])
  out=np.zeros((4,n));cnt=np.zeros((3,n),np.int32)
  ac=np.zeros(n,np.int32);diag=np.zeros((n,3))
  stride=[u//dist.itemsize for u in dist.strides]
  if cost==None:cost=30 if s%2 else 15
  if slip==None:slip=20 if s==3 else 10
  nt=fn(z.book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*stride,dist.shape[1]==2,dist.itemsize==4,cap.ctypes.data,s,1,int(shock),out.ctypes.data,cnt.ctypes.data,buf,al.ctypes.data,plan.ctypes.data,ac.ctypes.data,start,capital,whole,ticket,margin,cost/10000,slip/10000,diag.ctypes.data,None if limits is None else limits.ctypes.data)
  assert 0<nt<=len(arr) and nt==cnt[0].sum() and np.all(out[0,start:]>0),(j,b,s,nt)
  f=np.empty(nt,dtype=br.D8)
  for col in f.dtype.names:f[col]=arr['quantity' if col=='qty' else col][:nt]
  dd=f['day'].astype(int);ii=f['id'].astype(int);qty=f['qty'];vol=f['price']*qty
  assert q['observed'][dd,ii].all() and mask[j,ii].all() and dd.min()>=start
  if whole:assert np.max(abs(qty-np.rint(qty)))<1e-8
  assert np.max(abs(f['fee']-ticket-abs(vol)*cost/10000))<1e-8
  cash=capital-np.cumsum(vol+f['fee'])
  if whole:assert cash.min()>-1e-6 and np.min(cash[qty>0]-margin*vol[qty>0])>-1e-6
  c=capital-np.bincount(dd,vol+f['fee'],minlength=n).cumsum()
  assert c.min()>-1e-6
  uni,inv=np.unique(ii,return_inverse=True)
  ht=np.zeros((n,len(uni)));np.add.at(ht,(dd,inv),qty);np.cumsum(ht,axis=0,out=ht)
  r=c[:-1]+(ht[:-1]*q['O'][1:,uni]).sum(1)
  er=np.max(abs(r[start:]-out[0,start+1:]))
  assert ht.min()>-1e-7 and er<2e-6,(j,b,s,er)
  v=out[0];info=[cnt[0].sum(),cnt[1].sum(),cnt[2].sum(),f['fee'].sum(),np.count_nonzero(ac),np.count_nonzero(cnt[0]),np.mean(c[start:-1]/v[start:-1]),*diag.sum(0),er]
  return v,ac,f,info,dict(nav=v,fees=out[1],turnover=out[2],exposure=out[3],orders=cnt[0],stops=cnt[1],reentry=cnt[2])
 if nominal:
  rows=[];pressure=[]
  for name in ['grezzo','capienza']:
   limits=capvol if name=='capienza' else None
   v=np.empty((91,5,4,n));credit=np.zeros_like(v);ac=np.empty_like(v,dtype=np.int16);f=[];sizes=[];di=[]
   for j,b,s in np.ndindex(v.shape[:3]):
    V,A,F,I,_=run(j,b,s,first)
    k=F['day'].astype(int);id0=F['id'].astype(int);l=location[id0];qty=F['qty'];assert (l>=0).all()
    if limits is not None:assert (qty<=limits[k,id0]+1e-7).all()
    u,inv=np.unique(l,return_inverse=True)
    shares=np.zeros((n,len(u)));np.add.at(shares,(k,inv),np.rint(qty))
    credit[j,b,s,1:]=np.cumsum((shares.cumsum(0)[:-1]*div[1:,u]).sum(1))
    v[j,b,s]=V+credit[j,b,s];ac[j,b,s]=A;f.append(F);sizes.append(len(F));di.append(I)
    if s==0:
     key=k*len(cols)+l;uniq,inverse=np.unique(key,return_inverse=True);amount=np.bincount(inverse,weights=abs(qty))
     days0,id1=divmod(uniq,len(cols));ratio=amount/volume[days0,id1]
     assert np.isfinite(ratio).all()
     pressure.append([name,'catalogo' if j==90 else 'panieri',models[b],len(uniq),int(sum(ratio>.10+1e-10)),int(sum(ratio>1+1e-10)),ratio.max(),I[8] if limits is not None else 0,credit[j,b,s,-1],(V[-1]/V[first])**(365.2425/(days[-1]-days[first]).days)-1])
   np.savez_compressed(T/(name+'.npz'),nav=v,credit=credit,azioni=ac,fills=np.concatenate(f),sizes=np.array(sizes).reshape(91,5,4),dates=q['dates'],mesi=months,start=first,info=np.array(di).reshape(91,5,4,-1),r=P['r'],models=models)
   print(name,sum(sizes),flush=True)
  df=pd.DataFrame(pressure,columns='caso gruppo modello slot oltre10 oltre100 massimo acquistiTagliati dividendi cagrSoloPrezzo'.split())
  df.groupby(['caso','gruppo','modello']).agg(dict(slot='sum',oltre10='sum',oltre100='sum',massimo='max',acquistiTagliati='sum',dividendi='median',cagrSoloPrezzo='median')).to_csv(O/'volume.csv',float_format='%.12g')
  return
 for j in range(91):
  for b in range(5):
   for s in range(4):
    v,ac,f,info,raw=run(j,b,s,0,whole=False,margin=0,slip=10 if s==3 else 0)
    np.testing.assert_array_equal(br.metrics(NS(z=z),raw,False),ref[j,b,s,:75])
    assert np.count_nonzero(ac)==ref[j,b,s,75]
 print('replica D2 ok',flush=True)
 for name,start,cap in [('base',first,10000),('lungo',months[0],10000),('piccolo',first,2500),('grande',first,50000)]:
  v=np.empty((91,5,4,n));ac=np.empty_like(v,dtype=np.int16);f=[];sizes=[];di=[]
  for j,b,s in np.ndindex(v.shape[:3]):
   V,A,F,I,_=run(j,b,s,start,capital=cap)
   v[j,b,s]=V;ac[j,b,s]=A;f.append(F);sizes.append(len(F));di.append(I)
  np.savez_compressed(T/(name+'.npz'),nav=v,azioni=ac,fills=np.concatenate(f),sizes=np.array(sizes).reshape(91,5,4),dates=q['dates'],mesi=months,start=start,info=np.array(di).reshape(91,5,4,-1),r=P['r'],models=models)
  print(name,len(f),sum(sizes),flush=True)
 other=[];priv=[];omitrows=[]
 for label,opt in [('base',{}),('basso',dict(cost=5)),('alto',dict(cost=50)),('ticket2',dict(ticket=2)),('margine0',dict(margin=0)),('stop50',dict(slip=50)),('frazioni',dict(whole=False,margin=0)),('continuo',dict(start=0))]:
  for b in range(5):
   v,ac,f,info,raw=run(90,b,0,**{'start':first,**opt})
   y0=v[first:];y=(days[-1]-days[first]).days/365.2425
   other.append([label,models[b],(y0[-1]/y0[0])**(1/y)-1,1-np.min(y0/np.maximum.accumulate(y0)),y0[0],y0[-1],*[(raw[k][first:]).sum() for k in ['orders','fees','stops']],np.count_nonzero(ac[first:])])
   if label=='base' and b in (1,2):
    for h in np.flatnonzero(ac):
     v1,a1,f1,i1,_=run(90,b,0,first,omit=h)
     omitrows.append([models[b],days[h].date(),(v1[-1]/10000)**(1/y)-1,1-np.min(v1[first:]/np.maximum.accumulate(v1[first:])),v[-1]/v1[-1]-1,i1[0],i1[4]])
   priv.append(v)
 np.savez_compressed(T/'sensibilita.npz',nav=priv)
 pd.DataFrame(other,columns='caso modello cagr dd iniziale finale ordini costi stop azioni'.split()).to_csv(O/'sensibilita.csv',index=False,float_format='%.12g')
 pd.DataFrame(omitrows,columns='modello data cagrSenza ddSenza vantaggioCumulato ordiniSenza interventiSenza'.split()).to_csv(O/'omissioni.csv',index=False,float_format='%.12g')
if __name__=='__main__':main('--prezzi' in sys.argv)
