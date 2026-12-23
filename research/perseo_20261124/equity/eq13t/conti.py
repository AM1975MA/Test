"""EQ13T. Stesso conto frazionario in valuta locale per le tre aree."""
from pathlib import Path
import numpy as np,pandas as pd,sys,ctypes as ct,subprocess
sys.path.insert(0,'et193')
import broker as br
T=Path('tmp12');R=Path('eq13t')
subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared','eq11/motore.cpp','-o','tmp12/motore.so'],check=True)
fn=ct.CDLL('tmp12/motore.so').run_et196
i,p,d=ct.c_int,ct.c_void_p,ct.c_double
fn.argtypes=list(br._load().argtypes)+[p,p,p,i,d,i,d,d,d,d,p,p,p,p,p,i];fn.restype=i
def sim(m,label,b,s):
 eq=b>=3;dyn=b==1;l=int(b in (1,4))
 ids=V['ids'][l]
 mode=V['mode'][l];w=V['w'][l]
 cap=q['g'];dist=brake if dyn else fixed
 alert=V['alert'][l] if b else zero
 if eq:
  w=np.ascontiguousarray((ids<cash)*.5)
  cap,dist,mode,alert=uncapped,none,mode0,zero
 book._buffers[5][:]=mode
 assert ids.flags.c_contiguous and w.flags.c_contiguous and alert.dtype==np.int32 and mode.dtype==np.uint8
 assert ids.min()>=0 and ids.max()<cash+2 and np.isfinite(w).all()
 stride=[u//dist.itemsize for u in dist.strides]
 impact=.003 if s%2 else .0015;slip=.002 if s==3 else .001
 def execute(last):
  book._market.days=last+1
  out=np.zeros((4,last+1));cnt=np.zeros((3,last+1),np.int32)
  ac=np.zeros(n,np.int32);diag=np.zeros((n,13));fac=np.ones((n,3))
  nt=fn(book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*stride,dist.shape[1]==2,dist.itemsize==4,cap.ctypes.data,s,1,int(not eq),out.ctypes.data,cnt.ctypes.data,buf,alert.ctypes.data,schedule.ctypes.data,ac.ctypes.data,0,10000.,0,1.,0.,impact,slip,diag.ctypes.data,None,None,None,fac.ctypes.data,int(eq))
  assert 0<nt<=len(arr) and nt==cnt[0].sum() and (out[0]>0).all(),(m,label,b,s,nt)
  return out[0],arr[:nt].copy(),ac,diag
 nav,f,ac,diag=execute(n-1)
 for end in mo[[12,36,48,72]]:
  part,f2,_,_=execute(int(end))
  np.testing.assert_array_equal(part,nav[:end+1])
  np.testing.assert_array_equal(f2,f[f['day']<end])
 k=f['day'];ii=f['id'];st=f['stop']>0
 qty=f['quantity'];v=f['price']*qty
 assert q['observed'][k,ii].all() and (ii<cash).all()
 assert not eq or (not st.any() and not ac.any())
 px=q['O'][k,ii].copy()
 kk,ll=k[st],ii[st]
 bar=q['PC'][kk,ll]*(1-(brake[kk-s//2,ll] if dyn else .055))
 assert ((q['L'][kk,ll]<=bar+1e-8)|(px[st]<=bar+1e-8)).all()
 px[st]=np.minimum(px[st],bar)*(1-slip)
 np.testing.assert_allclose(f['price'],px,rtol=0,atol=1e-8)
 np.testing.assert_allclose(f['fee'],1+abs(v)*impact,rtol=0,atol=1e-8)
 c=10000-np.bincount(k,v+f['fee'],minlength=n).cumsum()
 u,inv=np.unique(ii,return_inverse=True)
 ht=np.zeros((n,len(u)));np.add.at(ht,(k,inv),qty);np.cumsum(ht,axis=0,out=ht)
 recon=c[:-1]+(ht[:-1]*q['O'][1:,u]).sum(1)
 er=np.max(abs(recon-nav[1:]))
 assert ht.min()>-1e-6 and c.min()>-1e-6 and er<2e-6,(er,m,label,b,s,ht.min(),c.min())
 base=dict(area=m,ramo=label,modello=models[b],scenario=scenarios[s])
 np.savez_compressed(T/('_'.join(base.values())+'.npz'),nav=nav,ordini=f,avvisi=ac)
 for name,u,v in [('intero',0,82),('prima',0,48),('dopo',48,82)]:
  start=mo[u];last=mo[v];sl=(k>=start)&(k<last)
  val=nav[start:last+1];dd=1-val/np.maximum.accumulate(val)
  r=nav[mo[u+1:v+1]]/nav[mo[u:v]]-1
  results.append(dict(**base,periodo=name,inizio=days[start],fine=days[last],iniziale=val[0],finale=val[-1],
   cagr=(val[-1]/val[0])**(365.2425/(days[last]-days[start]).days)-1,dd=dd.max(),minimo=days[start+dd.argmax()],
   sharpe=12**.5*r.mean()/r.std(ddof=1),ordini=sl.sum(),stop=st[sl].sum(),costi=f['fee'][sl].sum(),avvisi=np.count_nonzero(ac[start:last]),blocchi=diag[start:last,2].sum(),errore=er))
 if s==0:
  for j in mo:months.append(dict(**base,data=days[j],capitale=nav[j]))
models=['UNICA','X','UO','PARI_D','PARI_X']
scenarios=['base','costo','ritardo','congiunto']
results=[];months=[]
for m in ['USA','EU','TR']:
 q={k:np.ascontiguousarray(v) for k,v in np.load(T/f'prices_{m}.npz').items()}
 days=pd.DatetimeIndex(q['dates']);n=len(days);cash=len(q['tickers'])-2
 mo=np.flatnonzero(~days.to_period('M').duplicated())
 assert len(mo)==83 and mo[-1]==n-1 and days[mo[48]]==pd.Timestamp('2024-01-02')
 book=br.Broker(q,q['bm'].item())
 buf=(br._Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 zero=np.zeros(n,np.int32);mode0=np.ones(n,np.uint8)
 fixed=np.full((n,2),.055);none=np.ones_like(fixed);uncapped=np.ones(n)
 for label in ['A','AM','CM','C']:
  V=dict(np.load(T/f'{m}_{label}.npz'));schedule=np.isin(np.arange(n),V['ix']).astype('u1')
  brake=np.load(T/label[0]/f'dist_{m}.npy')
  for b,s in np.ndindex(5,4):sim(m,label,b,s)
  print(m,label,flush=True)
d=pd.DataFrame(results)
assert len(d)==720
for sel,name in [(d.periodo=='intero','conti'),(d.periodo!='intero','fasi')]:
 d[sel].to_csv(R/(name+'.csv'),index=False,float_format='%.12g')
pd.DataFrame(months).to_csv(R/'mesi.csv',index=False,float_format='%.12g')
