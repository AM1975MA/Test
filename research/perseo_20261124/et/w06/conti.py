"""W06. Prezzi e moduli vengono ripristinati dalle versioni private indicate nelle impronte."""
import os,sys,warnings
sys.path.insert(0,'W05')
import motore as mt
from motore import *
warnings.filterwarnings('ignore',category=RuntimeWarning)
P=Path('W06')
Z=np.load(P/(m+'_origine.npz'));R=np.load(P/(m+'_fit.npz'))
d2={k:np.ascontiguousarray(v) for k,v in np.load(f'D2/tmp/prices_{m}.npz').items() if k not in ('UH','SA','sig','calendar','close')}
d2['risk_mode']=d2['risk_mode'].astype('u1')
assert np.array_equal(d2['tickers'][:-2],names[:-2]) and np.array_equal(q['dates'],d2['dates'])
localdist=np.load(P/(m+'_freno.npy'))
Dbook=br.Broker(d2,d2['bm'].item())
H=Z['ix'];K=H[Z['pair'][:,0]<c]
orig=pd.read_csv('tmp12/'+m+'_109.csv').query("date<'2026-11-02'")
assert (dates[K]==pd.to_datetime(orig.date)).all()
monthly=~dates[K].to_period('M').duplicated()
I=R['I'];assert np.array_equal(I[-55:],mo[27:-1]+1)
models=['U','E0013','E0414'];levels=[0,15,18,21]
rows=[];logs=[];audit=[];orders={};series={};choices=[];expos=[];daily=np.arange(n)
def draw(y): return np.max(1-y/np.maximum.accumulate(y))
def assemble(ix,pairs,base,state,mode,code,policy,src,reset=0,protect=True):
 # Pesi e riserva calcolati alla formazione. La correzione trail precede il fattore di esposizione.
 k=ix>=reset;ix=ix[k].copy();pairs=pairs[k].copy();base=base[k].copy();state=state[k].copy()
 assert np.all((pairs>=0)&(pairs<c)) and (np.diff(ix)>0).all()
 base[:,2]=state
 extra=np.array(list(map(int,code[1:] if code!='U' else '0000')),dtype='i4')
 e=code!='U'
 w0=base[:,1];w0=np.where(w0>.500001,w0+(1-w0)*extra[state.astype(int)]*.25,w0)
 if src=='D':
  X=np.load('D2/tmp/prices_'+m+'.npz')['close'];of=len(X)-n
  ret=np.diff(np.log(X[of+ix[:,None,None]-np.arange(64,0,-1)[None,:,None],pairs[:,None,:]]),axis=1)
 else:ret=lr[offset+ix[:,None,None]-np.arange(63,0,-1)[None,:,None],pairs[:,None,:]]
 both=np.isfinite(ret).all(2);ret=np.where(both[:,:,None],ret,np.nan)
 sig=np.nanstd(w0[:,None]*ret[:,:,0]+(1-w0[:,None])*ret[:,:,1],axis=1,ddof=1)*np.sqrt(252)
 res=1-.5*base[:,3];valid=(both.sum(1)>=30)&(sig>0)&np.isfinite(sig)
 factors=np.array([res]+[np.where(valid,np.minimum(1,v/100/sig),res) for v in levels[1:]])
 if src=='D':
  # ET190 applica le mappe di peso E soltanto dal primo rinnovo 2022
  factors[:,ix<mo[24]]=res[ix<mo[24]]
 data=d2 if src=='D' else q
 first=ix[ix>=mo[24]][0] if src=='D' else ix[0]
 activate=mo[24] if src=='D' else 0
 a=np.zeros(len(ix),'u1');b=np.ones(len(ix));fill=np.empty((n,2),'i8');wt=np.empty((n,2))
 vec=[ix,pairs,base,data['C'],data['low_observed'],data['width'],data['recover'],extra,a,b]
 assert ix.dtype==pairs.dtype==np.int64 and all(t.flags.c_contiguous for t in vec)
 trail(n,c+2,activate,int(first),len(ix),*[t.ctypes.data for t in vec],(2 if e else 1) if protect else 0,0,1,1,fill.ctypes.data,wt.ctypes.data)
 fill[:ix[0]]=c;wt[:ix[0]]=0.
 md=np.maximum(0,ix.searchsorted(daily,'right')-1)
 return (ix,fill,wt,mode.copy(),factors[:,md]/res[md],sig)
def local(ix,pp,code,reset=0,protect=True):
 day=daily[ix[0]:];p=pp[ix.searchsorted(day,'right')-1]
 rho=corr(lr[offset+day[:,None,None]-np.arange(63,0,-1)[None,:,None],p[:,None,:]])
 mode=np.zeros(n,'u1');mode[ix[0]:]=rho<.7
 w=weights(ix,pp,pp,np.zeros(len(ix),bool),rho[ix-ix[0]])
 pair=np.ascontiguousarray(np.where((w[:,0]<.5)[:,None],pp[:,::-1],pp))
 u=np.maximum(w[:,0],1-w[:,0]);ret=lr[offset+ix[:,None,None]-np.arange(63,0,-1)[None,:,None],pair[:,None,:]]
 both=np.isfinite(ret).all(2);s=np.nanstd(np.where(both[:,:,None],ret,np.nan),axis=1,ddof=1)
 state=2*(u>.7)+((s[:,0]>s[:,1])|(both.sum(1)<42))
 return assemble(ix,pair,np.c_[u,u,state,w[:,1]],state,mode,code,None,'L',reset,protect)
def history(code,src='D',reset=0):
 k=Z['pair'][:,0]<c
 return assemble(H[k],Z['pair'][k],Z['info'][k],Z['info'][k,2],Z['mode'],code,None,src,reset)
def account(goal,ratio,ledger='W',sc=0,brake=False,end=None,plain=False,full=True):
 ix,ids,w,mode=goal[:4];t=n if end is None else end+1
 sched=ix[ix<t-1];assert len(sched)>0
 wt=np.ascontiguousarray(w[:t]*ratio[:t,None])
 assert np.isfinite(wt).all() and wt.min()>=0 and wt.sum(1).max()<1.00000001
 book0=Dbook if ledger=='D' else book
 book0._market.days=t;book0._buffers[5][:t]=mode[:t]
 data=d2 if ledger=='D' else q
 cap=np.ones(t) if plain else data['g']
 dist=np.ones_like(fixed) if plain else localdist if brake=='fit' else d2['dist'] if brake else fixed
 out=np.zeros((4,t));cnt=np.zeros((3,t),np.int32)
 args=(book0._market,ids.ctypes.data,wt.ctypes.data,dist.ctypes.data,dist.shape[1],1,int(dist.shape[1]==2),0,cap.ctypes.data,sc,1,int(not plain),out.ctypes.data,cnt.ctypes.data,buf)
 if ledger=='D':
  nt=book0._run(*args);slip=.001 if sc==3 else 0.
 else:
  ac=np.zeros(t,np.int32);diag=np.zeros((t,13));fac=np.ones((t,3));schedule=np.zeros(t,'u1');schedule[sched]=1
  slip=.002 if sc==3 else .001
  nt=fn(*args,zero.ctypes.data,schedule.ctypes.data,ac.ctypes.data,0,10000.,int(whole),1.,.05 if whole else 0.,.003 if sc%2 else .0015,slip,diag.ctypes.data,None,None,None,fac.ctypes.data,int(plain),None,None,0)
 assert 0<=nt<=len(arr) and nt==cnt[0].sum() and (out[0]>0).all(),(m,nt)
 nav=out[0];f=arr[:nt].copy()
 ii=f['id'];k=f['day'];qty=f['quantity'];st=f['stop']>0
 assert (ii<c).all() and (k<t-1).all()
 assert not plain or not st.any()
 if full or (whole and ledger=='W'):
  px=data['O'] if ledger=='D' else mark
  prev=data['PC'] if ledger=='D' else pc
  valid=data['observed'] if ledger=='D' else ok
  assert valid[k,ii].all()
  if whole and ledger=='W':assert np.all(abs(qty-np.rint(qty))<1e-7)
  expected=px[k,ii].copy();ds=dist[k[st]-sc//2,ii[st]] if brake else .055
  expected[st]=np.minimum(expected[st],prev[k[st],ii[st]]*(1-ds))*(1-slip)
  assert np.allclose(f['price'],expected,rtol=1.e-10,atol=1e-8)
  amounts=qty*f['price']
  assert np.all(abs(1.+abs(amounts)*(.003 if sc%2 else .0015)-f['fee'])<1e-7)
  u,inv=np.unique(ii,return_inverse=True)
  ht=np.zeros((t,len(u)));np.add.at(ht,(k,inv),qty);np.cumsum(ht,axis=0,out=ht)
  cash=10000-np.bincount(k,amounts+f['fee'],minlength=t).cumsum()
  assert ht.min(initial=0)>=-1e-6 and cash.min()>-1e-5
  er=abs(cash[:-1]+(ht[:-1]*px[1:t,u]).sum(1)-nav[1:]).max()
  assert er<1e-5,er
  if whole and ledger=='W':nav[1:]+=np.cumsum((ht[:-1]*div[1:t,u]).sum(1))
 return nav,f
def report(tag,goal,ratio,ledger='W',brake=False,plain=False,check=False):
 for sc in [0,3]:
  y,f=account(goal,ratio,ledger,sc,brake,plain=plain)
  key=tag+'_'+str(sc);series[key]=y;orders[key]=f
  for start in [0,24,27,48]:
   if goal[0][0]>mo[start]+3 and start!=0:continue
   v=y[mo[start]:];ff=f[f['day']>=mo[start]];a=(dates[-1]-dates[mo[start]]).days/365.2425
   rows.append([m,tag,sc,82-start,100*np.expm1(np.log(v[-1]/v[0])/a),100*draw(v),v[0],v[-1],len(ff),sum(ff['stop']),ff['fee'].sum()])
  if check:
   for end in mo[28:-1]:
    p,fx=account(goal,ratio,ledger,sc,brake,end,plain,False)
    assert np.allclose(p,y[:end+1],atol=1e-7,rtol=0) and np.array_equal(fx,f[f['day']<end])
   audit.append([m,tag,sc,54,'esterno'])
 return series[tag+'_0']
one=np.ones(n)
def select(lib,groups,ledger,brakes):
 # Esegue ogni conto interno su un orizzonte che termina prima della nuova decisione.
 labels=list(lib);Y={k:account(v[0],v[1],ledger,0,brakes[k])[0] for k,v in lib.items()}
 res={a:[] for a in groups}
 for month in range(37 if ledger=="D" else 27,82):
  cut=mo[month-1]+int(ledger=='W');h=mo[month]+int(ledger=='W');assert h-cut>=5
  nav={}
  for k,(g,r) in lib.items():
   assert (g[0]<cut).sum()>=12
   if ledger=='D':assert len(set(dates[g[0][(g[0]>=mo[24])&(g[0]<cut)]].to_period('M')))>=12
   y,_=account(g,r,ledger,0,brakes[k],cut,full=False)
   assert np.allclose(y,Y[k][:cut+1],atol=1e-7,rtol=0)
   nav[k]=(y[-1],draw(y[mo[24]:] if ledger=='D' else y));logs.append([m,k,dates[h],dates[cut],*nav[k]])
  for name,group in groups.items():
   base=group[0];best=base
   for k in group[1:]:
    if nav[k][1]<=nav[base][1]+1.e-12 and nav[k][0]>nav[base][0]+1.e-7 and nav[k][0]>nav[best][0]:best=k
   res[name].append(best);choices.append([m,name,dates[h],dates[cut],best,h-cut])
 audit.append([m,ledger,0,(45 if ledger=='D' else 55)*len(lib),'interno'])
 return res
def ratio(g,v):return g[4][levels.index(v)]
def pad(events,values):
 return np.asarray(values)[np.maximum(0,np.searchsorted(events,daily,'right')-1)]
def simple(ix,pp):
 ids=np.full((n,2),c,dtype='i8');w=np.zeros((n,2))
 ids[ix[0]:]=pad(ix,pp)[ix[0]:];w[ix[0]:]=.5
 return (ix,ids,w,np.zeros(n,'u1'))
def combine(keys,lib):
 # Le decisioni mensili sono fissate prima del primo ordine del mese. Ogni ricetta conserva il suo stato virtuale.
 a=lib[keys[0]][0]
 ids=a[1].copy();w=np.zeros_like(a[2]);mode=a[3].copy()
 for j,k in enumerate(keys,27):
  g,r=lib[k];sl=slice(mo[j]+1,mo[j+1]+1)
  ids[sl]=g[1][sl];w[sl]=g[2][sl]*r[sl,None];mode[sl]=g[3][sl]
 return (I[-55:],ids,w,mode)
