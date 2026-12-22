"""Motore di ET182. Ripetizione cronologica e verifica dei controlli."""
from select182 import *
from broker import Broker
import ctypes as ct,itertools,time,multiprocessing as mp
ctrail=ct.CDLL(str(W/'trail.so')).targets
i=ct.c_int;v=ct.c_void_p
ctrail.argtypes=[i]*5+[v]*10+[i]*4+[v]*2
ctrail.restype=None
SC=['base','cost','lag','joint']
STRAT={'F7':'F7','UNICA':'U0000','E14':'E0000','E0013':'E0013','E0414':'E0414','E14+C':'E0000+C','E0013+C':'E0013+C','E0414+C':'E0414+C'}
GRID=['E'+''.join(a)+suffix for suffix in ('','+C') for a in itertools.product('01234',repeat=4)]
@lru_cache(None)
def digit(t):return np.array(list(map(int,t)),np.int32)
def loadq(m):
 z=np.load(W/f'prices_{m}.npz')
 q={k:np.ascontiguousarray(z[k]) for k in z.files if k not in ('calendar','close','UH','SA','sig')}
 q['risk_mode']=q['risk_mode'].astype(np.uint8)
 return q
@lru_cache(None)
def market(m):
 q=loadq(m);days=pd.DatetimeIndex(q['dates']);start=days.get_loc('2022-01-03');n=len(days)
 book=Broker(q,q['bm'].item());assert np.shares_memory(book._buffers[5],q['risk_mode'])
 cash=len(q['tickers'])-2
 months=np.flatnonzero(~days.to_period('M').duplicated());months=months[months>=start];assert len(months)==59
 par=pd.read_csv('et12/dati/piani.csv',parse_dates=['date','prior','known']).query("market==@m and date<'2026-11-02'")
 k=days.get_indexer(par.date);test=k>=start
 cut=days.searchsorted(par[['prior','known']].min(axis=1),side='right')-1
 assert np.all(cut[test]<k[test])
 return NS(m=m,days=days,q=q,book=book,cash=cash,n=n,start=start,months=months,ix=k,test=test,cut=cut,
   stamp=days[k].to_period('M').asi8,first=k[test][0],y=(days[-1]-days[start]).days/365.2425,
   end=np.r_[k[1:],n-1],prev=[q[x].ctypes.data for x in ('C','low_observed','width','recover')],
   fixed=np.full((n,2),.055),nocap=np.ones(n),empty=np.zeros(len(k),np.uint8),unit=np.ones(len(k)))
@lru_cache(None)
def choices(m,typ):
 a=np.load(W/f'plans_{m}_{typ}.npz')
 assert np.array_equal(a['ix'],market(m).ix)
 return a['plan'],a['mode']
def setup():
 for m in M:market(m);choices(m,'D')
def pool(fn,jobs,n=7):
 with mp.get_context('fork').Pool(n) as ex:return list(ex.imap(fn,jobs,chunksize=1))
def path(m,r,typ='D'):
 z=market(m);q=z.q;allp,mode=choices(m,typ);a=allp[r]
 j=a[:,0].astype(int);h=a[:,1].astype(int);w=a[:,3]
 ids=np.ascontiguousarray(np.where((w<.5)[:,None],a[:,[1,0]],a[:,:2]),np.int64)
 confirmed=np.maximum(w,1.-w)>.7
 state=confirmed.astype(int)*2
 idx=np.flatnonzero(z.test)
 ii=z.ix[idx,None]-np.arange(64,0,-1)
 rows=ii[:,:,None];cols=ids[idx,None,:]
 close=np.where(q['low_observed'][rows,cols],q['C'][rows,cols],np.nan)
 ret=np.diff(np.log(close),axis=1)
 ret[~np.isfinite(ret).all(2)]=np.nan
 vol=np.nanstd(ret,axis=1,ddof=1)
 state[idx]+=(vol[:,0]>vol[:,1])|(np.isfinite(ret[:,:,0]).sum(1)<42)
 p=np.column_stack([np.maximum(a[:,2],1-a[:,2]),np.maximum(w,1-w),state,a[:,4]])
 p[ids[:,0]==z.cash,:2]=.5
 return NS(z=z,r=r,typ=typ,raw=a,ids=ids,mode=mode[r],info=p)
def run(t,rule='E0000',sc='base',*,flip=None,scale=None,trail=None,brake=None,reserve=True,reentry=True,shock=True,cap=True,details=False,output=False):
 z=t.z;q=z.q
 if flip is None:flip=z.empty
 if scale is None:scale=z.unit
 assert flip.dtype==np.uint8 and scale.dtype==float and flip.shape==scale.shape==z.ix.shape and flip.flags.c_contiguous and scale.flags.c_contiguous
 kind=rule[0];policy=-1 if rule=='F7' else {'PARI':2,'DUE':3,'SOLO':4}.get(rule[1:5],1)
 if trail is None:trail=2 if kind in 'ET' else 1
 if brake is None:brake=kind in 'EB'
 digits=digit(rule[1:5] if policy==1 else '0000')
 ids=np.empty((z.n,2),np.int64);w=np.empty((z.n,2))
 ctrail(z.n,z.cash+2,z.start,z.first,len(z.ix),z.ix.ctypes.data,t.ids.ctypes.data,t.info.ctypes.data,*z.prev,digits.ctypes.data,flip.ctypes.data,scale.ctypes.data,trail,0,policy,reserve,ids.ctypes.data,w.ctypes.data)
 q['risk_mode'][:]=t.mode
 g=q['g7'] if policy==-1 else q['g'] if cap else z.nocap
 if output:return ids,w
 return z.book.run(ids,w,q['dist'] if brake else z.fixed,g,sc,reentry,shock,details=details)
def features(t):
 z=t.z;q=z.q;idx=np.flatnonzero(z.test);cols=t.ids[idx,None,:]
 rows=(z.cut[idx,None]-np.arange(63,-1,-1))[:,:,None]
 c=np.where(q['low_observed'][rows,cols],q['C'][rows,cols],np.nan)
 o=np.where(q['observed'][rows,cols],q['O'][rows,cols],np.nan)[:,1:]
 lr=np.log(c[:,1:]/c[:,:-1])
 bal=np.log(c[:,1:]/o)-np.log(o/c[:,:-1])
 ok=((c[:,:-1]>0)&(c[:,1:]>0)&(o>0)).all(axis=2)
 r=np.where(ok,lr[:,:,1]-lr[:,:,0],np.nan);b=np.where(ok,bal[:,:,1]-bal[:,:,0],np.nan)
 s=r[:,-21:];nv=ok.sum(1);ns=ok[:,-21:].sum(1)
 scale=np.nanstd(r,axis=1,ddof=1);vol=np.nanstd(np.where(ok[:,:,None],lr,np.nan),axis=1,ddof=1)
 feat=np.column_stack((np.nansum(s,axis=1)/(scale*np.sqrt(ns)),np.nansum(r,axis=1)/(scale*np.sqrt(nv)),np.nansum(b[:,-21:],axis=1)/(scale*np.sqrt(ns)),np.nanmean(np.sign(s),axis=1),np.log(vol[:,1]/vol[:,0]),t.info[idx,1]>.7))
 feat[(nv<48)|(ns<16)|(scale<1e-12)|(vol.min(1)<1e-12)]=np.nan
 return feat
def learn(t):
 z=t.z;q=z.q;ix=np.flatnonzero(z.test)
 ref=run(t)['nav'];x=features(t);Y=[]
 flip=z.empty.copy()
 for e in ix:
  k=z.ix[e];end=z.end[e];j,h=t.ids[e]
  valid=q['observed'][np.ix_([k,end],[j,h])].all()
  s=np.log(q['O'][end,[j,h]]/q['O'][k,[j,h]])
  win=1. if s[1]-s[0]>1.e-12 else 0. if s[1]-s[0]<-1.e-12 else .5
  flip[e]=1
  inv=run(t,flip=flip)['nav'];flip[e]=0
  assert abs(inv[k]-ref[k])<1e-7
  gain=np.log(inv[end]/ref[end])
  Y.append((win if valid else np.nan,gain,s[1]-s[0] if valid else np.nan))
 mature=z.days[np.minimum(z.end[ix]+1,z.n-1)].to_period('M').asi8.copy()
 mature[z.end[ix]==z.n-1]=999999
 return np.column_stack((x,Y,z.stamp[ix],mature,np.full(len(ix),M.index(z.m))))
def train(task):
 typ,r=task
 dat=np.concatenate([learn(path(m,r,typ)) for m in M])
 return from_pairs(dat)
def from_pairs(dat):
 pred=np.full((len(dat),2),np.nan); elig=np.isfinite(dat).all(1);month=dat[:,9].astype(int);region=dat[:,11].astype(int)
 for q in range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3):
  tr=elig&(dat[:,10]<q);te=np.isfinite(dat[:,:6]).all(1)&(month>=q)&(month<q+3)
  ww=np.zeros(len(dat))
  for j in range(3):
   sel=tr&(region==j)
   mo,cnt=np.unique(month[sel],return_counts=True)
   if len(mo)<12:break
   ww[sel]=1/(3*len(mo)*cnt[np.searchsorted(mo,month[sel])])
  else:
   x=dat[tr,:6];y=dat[tr,6:8];w=ww[tr]
   mu=w@x;s=np.sqrt(w@((x-mu)**2));s[s<1e-10]=1.
   h=np.clip((x-mu)/s,-3,3);xx=np.clip((dat[te,:6]-mu)/s,-3,3)
   av=w@h;prior=w@y;u=h-av
   beta=np.linalg.solve((u.T*w)@u+np.eye(6),(u.T*w)@(y-prior))
   pred[te]=(prior-av@beta)+xx@beta
 pred[:,0]=np.clip(pred[:,0],0,1)
 return np.column_stack((dat,pred))
def signal(t,res,pol):
 z=t.z;d=res[res[:,11]==M.index(z.m)];flip=z.empty.copy()
 pp=d[:,12]>.5;vv=d[:,13]>0
 flip[z.test]=dict(P=pp,V=vv,C=pp&vv,REF=pp&False,STRONG=(d[:,12]>.55)&vv)[pol]
 return flip
def metr(t,x):
 z=t.z;v=x['nav'][z.start:];sl=slice(z.start,-1)
 return [(v[-1]/v[0])**(1/z.y)-1,1-np.min(v/np.maximum.accumulate(v)),x['orders'][sl].sum(),x['stops'][sl].sum(),x['fees'][sl].sum(),x['turnover'][sl].sum()/z.y,x['reentry'][sl].sum(),v[0],v[-1]]
MET='cagr dd orders stops fees turnover reentry nav0 nav1'.split()
def check():
 setup()
 d=train(('D',0))
 pre=pd.read_csv('et181/previsioni.csv');y=pd.read_csv('et181/esiti.csv')
 for k,l in [(6,y.win),(7,y.gain),(12,pre.p),(13,pre.v)]:
  print(k,np.nanmax(np.abs(d[:,k]-l)),np.sum(np.isnan(d[:,k])!=l.isna()),flush=True)
 f=pd.read_csv('et181/conti.csv').query("period=='tot'");rows=[]
 for m in M:
  t=path(m,0);z=t.z
  for name,id in STRAT.items():
   r=id.split('+')[0];pol='C' if '+' in id else 'REF'
   for sc in SC:
    x=run(t,r,sc,flip=signal(t,d,pol));s=metr(t,x)
    b=f[(f.market==m)&(f.ref==r)&(f.policy==pol)&(f.scenario==sc)].iloc[0]
    rows.append([m,name,sc,*s,s[0]-b.cagr,s[1]+b.mdd,s[2]-b.orders,s[3]-b.stops])
 out=pd.DataFrame(rows,columns=['market','strategy','scenario',*MET,'cagr_err','dd_err','order_err','stop_err'])
 write(out,'parita_conti.csv')
 print(out.groupby(['market','strategy'])[['cagr_err','dd_err','order_err','stop_err']].agg(lambda x:np.abs(x).max()))
 assert abs(out.iloc[:,-4:]).max().max()<1e-8
 for k,l in [(6,y.win),(7,y.gain),(12,pre.p),(13,pre.v)]:np.testing.assert_allclose(d[:,k],l,atol=1.e-9,rtol=0,equal_nan=True)
if __name__=='__main__':check()
