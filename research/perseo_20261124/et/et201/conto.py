from pathlib import Path
import numpy as np,pandas as pd,sys,ctypes as ct,subprocess
from types import SimpleNamespace as NS
D=Path(__file__).resolve().parent;R=D.parent;T=R/'tmp201';O=D/'out'
T.mkdir(exist_ok=True);O.mkdir(exist_ok=True)
sys.path.insert(0,str(R/'et193'))
import motore as br
from broker import _Fill
models=['UNICA','UO','X','F7','C']
keys=['UNICA','UNICA+O_7','DIN+difese','F7','DIN+difese']
scenarios=['base','costo','ritardo','congiunto']
def main():
 nominal=True
 subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared',str(T/'motore.cpp'),'-o',str(T/'motore.so')],check=True)
 fn=ct.CDLL(str(T/'motore.so')).run_et196
 i,p,d=ct.c_int,ct.c_void_p,ct.c_double
 fn.argtypes=list(br.br._load().argtypes)+[p,p,p,i,d,i,d,d,d,d,p,p,p];fn.restype=i
 a=np.load(T/'piani_TR.npz');P={k:a[k] for k in a.files}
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
  threshold=np.zeros(q['O'].shape);threshold[:,cols]=.05*hist
  tight=np.zeros(q['O'].shape);tight[:,cols]=np.floor(.01*hist)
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
 log=[]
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
  ac=np.zeros(n,np.int32);diag=np.zeros((n,3+2*5))
  stride=[u//dist.itemsize for u in dist.strides]
  if cost==None:cost=30 if s%2 else 15
  if slip==None:slip=20 if s==3 else 10
  sub=0
  nt=fn(z.book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*stride,dist.shape[1]==2,dist.itemsize==4,cap.ctypes.data,s,1,int(shock),out.ctypes.data,cnt.ctypes.data,buf,al.ctypes.data,plan.ctypes.data,ac.ctypes.data,start,capital,whole,ticket,margin,cost/10000,slip/10000,diag.ctypes.data,None if limits is None else limits.ctypes.data,None if name=='L' else threshold.ctypes.data)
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
  limits=tight if name=='P' else capvol
  v=np.empty((len(P['ids']),3,4,n));credit=np.zeros_like(v);ac=np.empty_like(v,dtype=np.int16);f=[];sizes=[];di=[]
  for j,b,s in np.ndindex(v.shape[:3]):
   V,A,F,I,_=run(j,b,s,first)
   k=F['day'].astype(int);id0=F['id'].astype(int);l=location[id0];qty=F['qty'];assert (l>=0).all()
   if limits is not None:assert (qty<=limits[k,id0]+1e-7).all()
   u,inv=np.unique(l,return_inverse=True)
   shares=np.zeros((n,len(u)));np.add.at(shares,(k,inv),np.rint(qty))
   credit[j,b,s,1:]=np.cumsum((shares.cumsum(0)[:-1]*div[1:,u]).sum(1))
   v[j,b,s]=V+credit[j,b,s];ac[j,b,s]=A;f.append(F);sizes.append(len(F));di.append(I)
  if name=='L':
   ref=np.load(R/'tmp198'/'L.npz')
   np.testing.assert_array_equal(v[:91],ref['nav'])
   np.testing.assert_array_equal(ac[:91],ref['azioni'])
   np.testing.assert_array_equal(np.concatenate(f)[:len(ref['fills'])],ref['fills'])
  np.savez_compressed(T/(name+'.npz'),nav=v,credit=credit,azioni=ac,fills=np.concatenate(f),sizes=np.array(sizes).reshape(v.shape[:3]),dates=q['dates'],mesi=months,start=first,info=np.array(di).reshape(*v.shape[:3],-1),r=P['r'],models=models[:3])
  print(name,sum(sizes),len(log),flush=True)
  # Ripartenze vere da contanti, finestre chiuse all'apertura finale.
  primary=log;log=extra_log
  for capital,start,end in [(c,first,n-1) for c in [5000,10000,25000]]+[(10000,k,h) for k,h in zip(months[24:-12],months[36:])]:
   for b,s in np.ndindex(3,4):
    V,A,F,I,_=run(90,b,s,start,capital)
    F=F[F['day']<end];days0=F['day'].astype(int);ii=F['id'].astype(int);l=location[ii];assert (l>=0).all()
    u,inv=np.unique(l,return_inverse=True)
    shares=np.zeros((n,len(u)));np.add.at(shares,(days0,inv),np.rint(F['qty']))
    value=V.copy();value[1:]+=np.cumsum((shares.cumsum(0)[:-1]*div[1:,u]).sum(1))
    value=value[start:end+1]
    if start==first and end==n-1 and capital==10000:np.testing.assert_allclose(value,v[90,b,s,start:],rtol=0,atol=1e-8)
    rows.append([name,capital,days[start].date(),days[end].date(),models[b],scenarios[s],value[-1],value[-1]/capital-1,(value[-1]/capital)**(365.2425/(days[end]-days[start]).days)-1,1-min(value/np.maximum.accumulate(value)),len(F),F['stop'].sum(),F['fee'].sum()])
  log=primary
 pd.DataFrame(rows,columns='conto capitale inizio fine modello scenario finale rendimento cagr calo ordini stop costi'.split()).to_csv(O/'partenze.csv',index=False,float_format='%.12g')
 pd.DataFrame(log,columns='caso j b s seduta id esistenti richiesti prezzo limite'.split()).to_csv(T/'tagli.csv',index=False)
if __name__=='__main__':
 t=(R/'et196/motore.cpp').read_text()
 t=t.replace('diag[3*k','diag[13*k')
 t=t.replace('if(qty>limit)diag[13*k+1]+=1;',"""if(qty>limit){
     diag[13*k+1]+=1;
     double *t=diag+13*k+3+r*5;
     t[0]=1+b.t[i].id;t[1]=units[i];t[2]=qty;t[3]=px[i];t[4]=limit;
    }""")
 assert 'double *t=diag' in t and 'diag[3*k' not in t
 t=t.replace("const double* limits)","const double* limits,const double* threshold)")
 t=t.replace("out.trade(k,b.t[i].id,px[i],amount,fee,false);","""if(threshold && -qty>threshold[row+b.t[i].id]+1.e-7)fee+=.005*std::abs(amount);
                    out.trade(k,b.t[i].id,px[i],amount,fee,false);""")
 t=t.replace("out.trade(k,j,px,-proceeds*initial,fee*initial,true);","""if(threshold && held.x[i]*initial>threshold[row+j]+1.e-7)fee+=.005*proceeds;
            out.trade(k,j,px,-proceeds*initial,fee*initial,true);""")
 assert t.count('threshold')==5
 (T/'motore.cpp').write_text(t)
 main()
