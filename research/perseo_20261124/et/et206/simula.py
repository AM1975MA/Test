"""ET206. Eseguire dalla radice di EQ12 con integrazioni descritte nel README."""
from pathlib import Path
import numpy as np,pandas as pd,sys,ctypes as ct,warnings,gc
sys.path[:0]=['eq12','et193']
import broker as br
from etichette import ambiente,collega,run,path,TEST
warnings.filterwarnings('ignore',category=RuntimeWarning)
collega()
T=Path('tmp12');R=Path('out');V=Path('priv')
fn=ct.CDLL('tmp12/motore.so').run_et196
i,p,d=ct.c_int,ct.c_void_p,ct.c_double
fn.argtypes=list(br._load().argtypes)+[p,p,p,i,d,i,d,d,d,d,p,p,p,p,p,i];fn.restype=i
sc=['base','costo','ritardo','congiunto']
blocks=['U','D','E14','E0013','E0414']
def name(b,s,o):
 return {('U',0,0):'UNICA',('U',0,1):'UO',('D',1,1):'X'}.get((b,s,o),b+('-A' if s else '-F')+('O' if o else ''))
grid={name(b,s,o):(b,s,o) for b in blocks for s in range(2) for o in range(2)}
models={**grid,'F7':('F7',0,0),'PARI':('PARI',0,0)}
rows=[];audit=[];notes=[]
def signal(m,tag):
 z=ambiente(m,T/tag);r0=dict(np.load(T/f'{m}_{tag}.npz'))
 assert np.array_equal(z.ix[z.test],r0['ix'])
 for df,a,b in [(pd.read_csv(T/f'weekly_{m}_{tag}.csv'),'ultimo_esito','mese'),(pd.read_csv(T/tag/'din.csv'),'ultimoEsito','cutoff'),(pd.read_csv(T/tag/'freno.csv'),'fine','mese')]:
  assert (df[a]<=df[b]).all() if b=='cutoff' else (df[a]<df[b]).all()
 p0=dict(np.load(f'esecuzione/{tag}/piani.npz')) if m=='TR' else None
 for j in ([90]+list(range(90)) if m=='TR' and tag=='C' else [90]):
  r=TEST[j]
  u=path(m,r,'D');e=path(m,r,'NO_CLUSTER')
  if not r:
   A=r0['alert'];ix=r0['ix'];du,dx=r0['ids'];wu,wx=r0['w'];mu,mx=r0['mode']
  else:
   A=p0['alert'][j];ix=p0['ix'];du,dx=p0['ids'][j,[0,4]];wu,wx=p0['w'][j,[0,4]];mu,mx=p0['mode'][j,[0,4]]
  qs={'U':(du,wu,mu,A[0]),'D':(dx,wx,mx,A[1]),'PARI':(du,np.ascontiguousarray((du<z.cash)*.5),mu,A[0])}
  for label,rule,t in [('F7','F7',u),('E14','E0000',e),('E0013','E0013',e),('E0414','E0414',e),('check','U0000',u)]:
   ids,w=run(t,rule,output=True)
   if label=='check':
    np.testing.assert_allclose(w,wu,atol=1.e-13);assert np.array_equal(ids,du);continue
   if label=='F7': assert np.array_equal(ids,du)
   if label=='E14':assert np.array_equal(ids,dx)
   qs[label]=(ids,w,mu if label=='F7' else mx,A[int(label!='F7')])
  yield r,ix,qs
def alt(q,ix,qs,r):
 # Riproduce EQ16/17 H al solo livello dei nomi mantenendo le scelte di gestione C.
 names=pd.Index(q['tickers']);orig=pd.read_csv('inputs/Perseo_F29/frozen/m5/plan_TR.csv')
 d=pd.read_csv('work/tmp16/proposte_H.csv').query("market=='TR' and replica==@r and passed")
 altq={b:tuple(x.copy() for x in args) for b,args in qs.items()}
 plan=np.load("esecuzione/C/plans_TR_D.npz")
 for e,k in enumerate(plan['ix']):
  end=plan['ix'][e+1] if e+1<len(plan['ix']) else len(q['dates'])
  if not (plan['plan'][r,e,6] or (d.event==e).any()):continue
  if e==56 and not plan['plan'][r,e,6]:continue
  date=str(q['dates'][k])[:10];target=d[d.date==date]
  init=orig[orig.date==date].iloc[0]
  other=target.iloc[0] if len(target) else init
  after=set(names.get_indexer([other.a,other.b])); assert min(after)>=0
  for b,(ids,w,mode,alerts) in altq.items():
   before=set(qs['U'][0][k])
   if before==after:continue
   old,=before-after;new,=after-before
   ii=ids[k:end];aa=alerts[k:end];ii[ii==old]=new;aa[aa==old+1]=new+1
 return altq
def account(m,typ):
 q={k:np.ascontiguousarray(v) for k,v in np.load(T/f'prices_{m}.npz').items()}
 day=pd.DatetimeIndex(q['dates']);n=len(day);cash=len(q['tickers'])-2;mo=np.flatnonzero(~day.to_period('M').duplicated())
 assert len(mo)==83 and mo[-1]==n-1
 P=typ!='Q'; area=m if not P else typ
 if P:
  axes=np.load('conto_TR/assi.npz');assert np.array_equal(axes['names'],q['tickers'][:-2]) and np.array_equal(axes['dates'],q['dates'])
  z=np.load('conto_TR/barre.npz');op,lo,hi,cl,vol,div,sp,obs=np.moveaxis(z['raw'],2,0)
  pc=z['pc'];hist=z['med'];div=np.nan_to_num(div)
  valid=(obs==1)&(vol>0)&(lo>0)&(hi>=lo)&(cl>0)&(op>0)&(op<=hi+1e-6)&(op>=lo-1e-6)
  ok=(op>0)&np.isfinite(op)&(pc>0)
  if typ=='PV':ok&=valid
  mark=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
  threshold=np.zeros_like(q['O']);threshold[:,:cash]=.05*hist
  lim=np.zeros_like(threshold);lim[:,:cash]=np.floor(.01*hist)
  for k,v in [('O',mark),('PC',np.where(pc>0,pc,mark)),('L',lo),('observed',ok),('low_observed',ok)]:q[k][:,:cash]=v
 book=br.Broker(q,q['bm'].item())
 if P:
  confirm=book._buffers[2];confirm[:,:cash]=np.where(np.isfinite(confirm[:,:cash]),cl,np.nan)
 buf=(br._Fill*(8*n))();arr=np.ctypeslib.as_array(buf)
 fixed=np.full((n,2),.055);none=np.ones_like(fixed);uncap=np.ones(n);zero=np.zeros(n,np.int32);mode0=np.ones(n,'u1')
 def sim(label,model,scenario,r,args):
  ids,w,mode,alert,dist=args
  eq=model=='PARI';cap=uncap if eq else q['g']
  book._buffers[5][:]=mode0 if eq else mode
  assert all(t.flags.c_contiguous for t in (ids,w,mode,alert,cap)) and ids.dtype==np.int64 and w.dtype==float and alert.dtype==np.int32
  assert ids.min()>=0 and ids.max()<cash+2 and np.isfinite(w).all() and (w.sum(1)<=1+1e-8).all()
  impact=.003 if scenario%2 else .0015;slip=.002 if scenario==3 else .001
  def calc(L):
   book._market.days=L;out=np.zeros((4,L));cnt=np.zeros((3,L),np.int32)
   ac=np.zeros(L,np.int32);diag=np.zeros((L,13));fac=np.ones((L,3))
   nt=fn(book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*[u//dist.itemsize for u in dist.strides],dist.shape[1]==2,dist.itemsize==4,cap.ctypes.data,scenario,1,int(not eq),out.ctypes.data,cnt.ctypes.data,buf,alert.ctypes.data,schedule.ctypes.data,ac.ctypes.data,0,10000.,int(P),1.,.05 if P else 0.,impact,slip,diag.ctypes.data,lim.ctypes.data if P else None,threshold.ctypes.data if P else None,None,fac.ctypes.data,int(eq))
   assert 0<nt<=len(arr) and nt==cnt[0].sum() and (out[0]>0).all(),(nt,model,area,r)
   return out[0],arr[:nt].copy(),ac,diag
  nav,f,ac,diag=calc(n)
  if r==0:
   for end in mo[[12,36,48,72]]:
    v2,f2,_,_=calc(int(end+1));assert np.array_equal(v2,nav[:end+1]) and np.array_equal(f2,f[f['day']<end])
  k=f['day'];ii=f['id'];st=f['stop']>0;qty=f['quantity'];v=f['price']*qty
  assert q['observed'][k,ii].all() and (ii<cash).all() and (k<n-1).all()
  px=q['O'][k,ii].copy();kk,ll=k[st],ii[st]
  bar=q['PC'][kk,ll]*(1-(.055 if dist.shape[1]==2 else dist[kk-scenario//2,ll].astype(float)))
  assert ((q['L'][kk,ll]<=bar+1e-8)|(px[st]<=bar+1e-8)).all()
  px[st]=np.minimum(px[st],bar)*(1-slip)
  assert abs(px-f['price']).max()<1.e-7
  extra=np.where(qty<-threshold[k,ii]-1e-7,.005,0.) if P else 0.
  assert abs(1+abs(v)*(impact+extra)-f['fee']).max()<1e-7
  c=10000-np.bincount(k,v+f['fee'],minlength=n).cumsum()
  u,inv=np.unique(ii,return_inverse=True)
  ht=np.zeros((n,len(u)));np.add.at(ht,(k,inv),np.rint(qty) if P else qty);np.cumsum(ht,axis=0,out=ht)
  er=np.max(abs(c[:-1]+(ht[:-1]*q['O'][1:,u]).sum(1)-nav[1:]))
  assert ht.min()>-1e-6 and c.min()>-1e-6 and er<2e-6,(area,label,model,er)
  if P:
   assert abs(qty-np.rint(qty)).max()<1e-8 and (qty<=lim[k,ii]+1e-7).all()
   nav[1:]+=np.cumsum((ht[:-1]*div[1:,u]).sum(1))
  rec=dict(area=area,ramo=label,modello=model,scenario=sc[scenario],paniere=r)
  key='_'.join(list(rec.values())[:-1])
  if r==0:
   np.savez_compressed(V/(key+'.npz'),date=day.values,nav=nav,ordini=f,avvisi=ac)
   if label in 'CA' and not P and model in ['UNICA','X','UO','PARI']:
    ref=np.load(T/(key.replace('PARI','PARI_D')+'.npz'))
    diff=abs(ref['nav']-nav).max();assert diff<1e-6 and np.array_equal(ref['ordini'],f),(diff,key)
    audit.append([key,'EQ13T',diff])
  if typ in ['P','PV'] and label in 'CH' and model=='X' and scenario in [0,3]:
   src='volume' if typ=='PV' else 'rettificata'
   diff=abs(nav[-1]-gold[src].loc[(label,sc[scenario],r)])
   assert diff<1e-6,(key,r,diff);audit.append([key+str(r),'EQ17',diff])
  rr=np.diff(np.log(nav[mo]));ret=np.expm1(rr);dd=1-nav/np.maximum.accumulate(nav)
  rows.append(dict(**rec,finale=nav[-1],cagr=(nav[-1]/10000)**(365.2425/(day[-1]-day[0]).days)-1,dd=dd.max(),minimo=day[dd.argmax()],sharpe=ret.mean()/ret.std(ddof=1)*12**.5,sortino=ret.mean()/np.sqrt(np.mean(np.minimum(ret,0)**2))*12**.5,ordini=len(k),stop=st.sum(),costi=f['fee'].sum(),avvisi=np.count_nonzero(ac),blocchi=diag[:,2].sum(),scambi_annui=(abs(v)/nav[k]).sum()*12/82,oltre_volume=(abs(qty)>np.nan_to_num(vol[k,ii])).sum() if P else None,volume_zero=(vol[k,ii]==0).sum() if P else None,errore=er))
  return nav
 for tag in ('CA' if typ!='PV' else 'C'):
  brake=np.load(T/tag/f'dist_{m}.npy')
  for r,ix,qs in signal(m,tag):
   if r and typ!='P':break
   schedule=np.isin(np.arange(n),ix).astype('u1')
   def args(qs,model):
    b,s,o=models[model];ids,w,mode,alert=qs[b]
    return ids,w,mode,alert if o else zero,none if b=='PARI' else brake if s else fixed
   for label in ([tag,'H'] if P and tag=='C' else [tag]):
    ss=alt(q,ix,qs,r) if label=='H' else qs
    if not r:np.savez_compressed(V/f'segnali_{area}_{label}.npz',ix=ix,**{b+str(i):a for b,ts in ss.items() for i,a in enumerate(ts)})
    for model in models:
     for scenario in ([0,3] if r else range(4)):
      sim(label,model,scenario,r,args(ss,model))
    if r==0:print(area,label,len(rows),flush=True)
   if r and r%10==0:print(r,len(rows),flush=True)
  if typ=='P' and tag=='C':pd.DataFrame(rows).to_csv(R/'parziale.csv',index=False)
 return None
gold={k:pd.read_csv(f'controlli/conti_{k}.csv').query('partenza==0').set_index(['regola','scenario','paniere']).finale for k in ['rettificata','volume']}
if __name__=='__main__':
 for m,typ in [('USA','Q'),('EU','Q'),('TR','Q'),('TR','PV'),('TR','P')]:
  account(m,typ);gc.collect()
  pd.DataFrame(rows).to_csv(R/'conti.csv',index=False);pd.DataFrame(audit,columns=['chiave','origine','errore']).to_csv(R/'replica.csv',index=False)
