"""Interventi selettivi. Il broker esteso è confrontato con gli esiti D2 di ET185."""
from origine import *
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
DT=np.dtype([('r','u2'),('mod','u1'),('day','u2'),('id','u2'),('qty','f8'),('price','f8'),('fee','f8'),('stop','u1')])
def launch(z,t,ids,w,base,sc,alert,plan,r,key,details):
 q=z.q;q['risk_mode'][:]=t.mode;dist=z.fixed if base=='UNICA' else q['dist']
 cap=z.nocap if base=='DIN' else q['g']
 d=z.n;out=np.zeros((4,d));cnt=np.zeros((3,d),np.int32)
 action=np.zeros(d,np.int32)
 assert w.flags.c_contiguous and ids.flags.c_contiguous and alert.dtype==np.int32 and plan.dtype==np.uint8
 stride=[s//dist.itemsize for s in dist.strides];buf=(br._Fill*(6*d))() if details else None
 nt=load6()(z.book._market,ids.ctypes.data,w.ctypes.data,dist.ctypes.data,*stride,dist.shape[1]==2,dist.itemsize==4,cap.ctypes.data,sc,1,int(base!='DIN'),out.ctypes.data,cnt.ctypes.data,buf,alert.ctypes.data,plan.ctypes.data,action.ctypes.data)
 assert nt>=0 and np.all(out[0]>0), (r,key,nt)
 x=dict(nav=out[0],fees=out[1],turnover=out[2],exposure=out[3],orders=cnt[0],stops=cnt[1],reentry=cnt[2])
 days=np.nonzero(action)[0];assert (np.diff(days)>=20).all() and (alert[days-sc//2]==action[days]).all()
 if not details:return x,action,None,None
 f=np.empty(nt,dtype=DT);f['r']=r;f['mod']=CID(key)
 source=np.ctypeslib.as_array(buf)[:nt]
 for s,h in [('day','day'),('id','id'),('qty','quantity'),('price','price'),('fee','fee'),('stop','stop')]:f[s]=source[h]
 i=f['day'].astype(int);j=f['id'].astype(int);vol=f['qty']*f['price']
 assert q['observed'][i,j].all() and (not r or masks[z.m][r-1,j].all())
 erfee=max(abs(f['fee']-1-abs(vol)*(.003 if sc%2 else .0015)))
 op=q['O'][i,j].copy();st=f['stop']>0;ii=i[st];jj=j[st]
 ds=q['dist'][ii-sc//2,jj].astype(float) if base!='UNICA' else .055
 op[st]=np.minimum(op[st],q['PC'][ii,jj]*(1-ds))*(.999 if sc==3 else 1.)
 erpx=np.max(abs(f['price']-op)/op)
 money=10000-np.bincount(i,vol+f['fee'],minlength=d).cumsum()
 unique,back=np.unique(j,return_inverse=True)
 ht=np.zeros((d,len(unique)));np.add.at(ht,(i,back),f['qty']);np.cumsum(ht,axis=0,out=ht)
 chk=money[:-1]+(ht[:-1]*q['O'][1:,unique]).sum(axis=1)
 err=np.max(abs(out[0,1:]-chk))
 assert err<1.e-6 and erfee<1.e-8 and erpx<1.e-10 and money.min()>-1.e-6 and ht.min()>-1.e-6
 return x,action,f,[z.m,key,SC[sc],len(f),err,erfee,erpx,money.min(),ht.min()]
def prepare(m):
 z=market(m);mi=M.index(m)
 b=np.load(T/f'input_{m}.npz');h=np.load(T/f'pred_{m}.npz')
 ev=pd.read_csv(O/f'calendario_{m}.csv');ks=b['ks'];sides=h['sides'];hits=h['hits']
 plan=np.isin(np.arange(z.n),z.ix).astype(np.uint8)
 acts={}
 wt,ref=input185(m);assert np.array_equal(wt,b['w'])
 names=b['id'][:,:,:2];extern=b['id'][:,:,2]
 j=np.arange(len(ks))
 for key in ['M','PIANI','W','FERMO','RISCHIO','OCCASIONE']:
  active=ev.primario.to_numpy().copy()
  if key=='M':active&=ev.mensile
  if key=='PIANI':active&=ev.piano
  u=ev.ultimo.to_numpy().clip(min=0) if key=='FERMO' else j
  assert np.array_equal(names[:,active],names[:,u[active]])
  assert np.array_equal(extern[:,active],extern[:,u[active]])
  risk=hits[:,u,0]&(key!='OCCASIONE')
  side=sides[:,u];choice=np.where(side==1,names[:,:,0],names[:,:,1])
  alerts=np.where(risk,-1,np.where((side>0)&(key!='RISCHIO'),choice+1,0))
  act=np.zeros((301,z.n),np.int32);act[:,ks[active]]=alerts[:,active]
  acts[key]=act
 return NS(plan=plan,ks=ks,w=wt,ref=ref,acts=acts,extra=ks[ev.extra&ev.primario])
def work(job):
 m,rs=job;z=market(m);v=inputs[m];zero=np.zeros(z.n,np.int32);start=z.months[24];end=z.n-1
 orders=[];stats=[];records=[];daily=[];history=[]
 for r in rs:
  t=path(m,r,'NO_CLUSTER');c=path(m,r,'D')
  mapped={}
  for k,key in enumerate(POL[:5]):mapped[key]=(t,*targets(t,v.w[r,k]),'DIN')
  for base in ['E14','UNICA','R3']:
   u=t if base=='R3' else c
   mapped[base]=(u,*apply(u,None,REC[base],output=True),'DIN' if base=='R3' else base)
  row=[];navlog=[];traces=[]
  for key in POL:
   if key in mapped:tag=key;flag=None
   elif '_' in key:tag,flag=key.split('_')
   else:tag='DIN';flag=key
   u,ids,w,base=mapped[tag]
   al=zero if flag is None else v.acts[flag][r]
   if tag in ['E14','UNICA'] and flag is not None:
    al=al.copy();same=(np.sort(ids,axis=1)==np.sort(mapped['DIN'][1],axis=1)).all(1)
    al[(~same)&(al>0)]=0
   trials=[]
   for sc in range(4):
    detail=sc==0 or (r in VALID or not r)
    x,ac,f,s=launch(z,u,ids,w,base,sc,al,v.plan,r,key,detail)
    if detail:stats.append(s)
    if not sc:
     orders.append(f)
     navlog.append(x['nav'][start:])
     traces.append(np.c_[ac[start:-1],x['orders'][start:-1],x['stops'][start:-1]])
    ix=np.nonzero(ac)[0];ix=ix[(ix>=start)&(ix<end)]
    vals=metrics(u,x,False)
    if key in ['DIN','E14','UNICA','R3']:
     np.testing.assert_array_equal(vals,v.ref[r,NOMI.index(key),sc])
    trials.append([*vals,(ac[ix]<0).sum(),(ac[ix]>0).sum(),np.isin(ix-sc//2,v.extra).sum(),(x['orders'][ix]>0).sum(),np.count_nonzero(al[start:end]),np.sum(x['orders'][start:end]>0)])
   row.append(trials)
  records.append(row);daily.append(navlog);history.append(traces)
 f=np.concatenate(orders)
 np.savez_compressed(T/f'ordini_{m}_{rs[0]:03}.npz',fills=f)
 return m,rs,np.array(records),np.array(daily),np.array(history,dtype=np.int32),stats
def simulate():
 global masks,inputs
 setup();load6()
 masks={m:np.load(W/f'mask_{m}.npy') for m in M}
 inputs={m:prepare(m) for m in M}
 data=np.zeros((301,3,len(POL),4,81));aud=[]
 for m in M:
  z=market(m);n=z.n-z.months[24];nav=np.zeros((301,len(POL),n));h=np.zeros((301,len(POL),n-1,3),np.int32)
  jobs=[(m,list(range(i,min(i+12,301)))) for i in range(0,301,12)]
  with mp.get_context('fork').Pool(7) as ex:
   for market0,rs,y,a,b,logs in ex.imap(work,jobs):
    data[rs,M.index(m)]=y;nav[rs]=a;h[rs]=b;aud.extend(logs)
  np.savez_compressed(T/f'percorsi_{m}.npz',nav=nav,attivita=h,dates=z.days[z.months[24]:].strftime('%Y-%m-%d').to_numpy(dtype='U10'))
  assert np.any(h[:,CID('W'),:,0]) and np.any(nav[:,CID('W')]!=nav[:,0])
  print(m,'riconciliato',flush=True)
 assert np.isfinite(data).all()
 np.savez_compressed(T/'conti.npz',y=data,pol=POL)
 d=pd.DataFrame(aud,columns='area regola scenario ordini nav fee px cash quote'.split())
 save6(d.groupby(['area','regola','scenario']).agg(conti=('ordini','size'),ordini=('ordini','sum'),errNAV=('nav','max'),errFee=('fee','max'),errPx=('px','max'),cassa=('cash','min'),quote=('quote','min')).reset_index(),'audit.csv')
if __name__=='__main__':simulate()
