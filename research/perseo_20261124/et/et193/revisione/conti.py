import numpy as np,pandas as pd,sys,ctypes as ct
from pathlib import Path
sys.path.insert(0,"et192")
import broker
dst=Path('secondo193')
broker._load=lambda:None
fn=ct.CDLL(str(dst/'lettura.so')).run_et186
i=ct.c_int;v=ct.c_void_p;s=ct.c_int64
fn.argtypes=[ct.POINTER(broker._Market),v,v,v,s,s,i,i,v,i,i,i,v,v,ct.POINTER(broker._Fill),v,v,v]
fn.restype=i
def market(m):
 src=np.load('tmp192/conti_'+m+'.npz');orig=src['nav'];original_actions=src['azioni']
 p=dict(np.load('tmp192/piani_'+m+'.npz'));ridx=p['r']
 assert np.array_equal(ridx,src['r'])
 oo=np.load('tmp/prices_'+m+'.npz');q={k:np.ascontiguousarray(oo[k]) for k in ('O','L','C','PC','observed','low_observed','gap','ud1','uneg','risk_mode','cooldown_rule','recovery','events','tickers','dist','g','dates')}
 d=pd.DatetimeIndex(q['dates']);n=len(d);t=p['mesi'][24];yr=(d[-1]-d[t]).days/365.2425
 q['risk_mode']=q['risk_mode'].astype(np.uint8)
 ud=q['ud1'];uneg=q['uneg'];ud[:t-1]=0.;uneg[:t-1]=0.
 book=broker.Broker(q,oo['bm'].item())
 assert np.shares_memory(ud,book._buffers[3]) and np.shares_memory(uneg,book._buffers[4])
 cap=q['g'];cap[:t]=1.
 ones=np.ones(n);zero=np.zeros(n,np.int32);pl=np.isin(np.arange(n),p['ix']).astype('u1')
 prices=np.zeros((4,n));counts=np.zeros((3,n),np.int32);actions=np.zeros(n,np.int32)
 dist=q['dist'];step=[j//dist.itemsize for j in dist.strides]
 assert step[1]==1 and dist.shape==q['gap'].shape
 ptr=lambda x: x.ctypes.data
 fills=(broker._Fill*(6*n))();trades=np.ctypeslib.as_array(fills)
 def sim(sc,defend=True,alert=True,audit=False):
  prices.fill(0);counts.fill(0);actions.fill(0)
  nt=fn(book._market,ptr(ids),ptr(w),ptr(dist),*step,False,dist.itemsize==4,ptr(cap if defend else ones),sc,1,int(defend),ptr(prices),ptr(counts),fills if audit else None,ptr(al if alert else zero),ptr(pl),ptr(actions))
  assert nt>=0 and counts[0].sum()>0 and (prices[0]>0).all()
  if audit:
   assert nt==counts[0].sum()
   f=trades[:nt];k=f['day'];j=f['id'];px=f['price'];vol=f['quantity'];fee=f['fee']
   assert q['observed'][k,j].all()
   expected=1.+np.abs(px*vol)*(.003 if sc%2 else .0015)
   feeerror=np.max(abs(fee-expected))
   amount=np.zeros(n)
   used,gj=np.unique(j,return_inverse=True)
   h=np.zeros((len(used),n))
   np.add.at(amount,k,-vol*px-fee)
   np.add.at(h,(gj,k),vol)
   linked=np.r_[10000.,10000.+np.cumsum(amount)[:-1]+np.sum(h.cumsum(1)[:,:-1]*q['O'][1:,used].T,axis=0)]
   er=np.max(abs(linked-prices[0]))
   assert er<1.e-6 and feeerror<1.e-8
   auditrows.append((m,r,sc,nt,er,feeerror,counts[0,t:].sum(),counts[1,t:].sum(),prices[1,t:].sum(),np.count_nonzero(actions)))
  return (prices[0,-1]/prices[0,t])**(1/yr)-1
 nav=np.empty((91,4,n));a0=np.zeros((91,4,n),np.int32);runs=[];auditrows=[]
 for ix,r in enumerate(ridx):
  ids=p['ids'][ix,4];w=p['w'][ix,4];al=p['alert'][ix,1].astype(np.int32)
  assert ids.flags.c_contiguous and ids.dtype==np.int64 and w.flags.c_contiguous and w.dtype==float
  book._buffers[5][:]=p['mode'][ix,4]
  dates=np.flatnonzero(al);assert np.all(al[dates]>0) and np.all(dates>=t) and not pl[dates].any()
  active=p['ix'][np.searchsorted(p['ix'],dates,side='right')-1]
  assert ((d[dates]+pd.Timedelta(days=7)).to_period('M')==d[dates].to_period('M')).all()
  assert (d[active].to_period('M')==d[dates].to_period('M')).all()
  for sc in range(4):
   for j,df,alerts in [(4,False,False),(6,False,True),(7,True,False)]:
    sim(sc,df,alerts);np.testing.assert_array_equal(prices[0],orig[ix,j,sc]);np.testing.assert_array_equal(actions,original_actions[ix,j,sc])
   g=sim(sc,audit=True);nav[ix,sc]=prices[0];a0[ix,sc]=actions
   k=np.flatnonzero(actions);assert (np.diff(k)>=20).all() and (actions[k]==al[k-sc//2]).all()
   assert np.array_equal(prices[0,:t+1+sc//2],orig[ix,4,sc,:t+1+sc//2])
  for b in np.flatnonzero(a0[ix,0]):
   save=al[b];al[b]=0
   g=sim(0);assert actions[b]==0
   runs.append([m,r,"avviso",str(d[b].date()),str(d[b].date()),1,g,np.count_nonzero(actions)])
   al[b]=save
  dates=np.arange(t,n-1)
  gap=(w[dates]*q['gap'][dates[:,None]-1,ids[dates]]).sum(-1)
  shock=((ud[dates-1]>=.70)&(gap<=-.032))|((uneg[dates-1]>=.75)&(gap<=-.044))
  events=dates[(cap[dates]<1)|shock]
  for ev in np.split(events,np.flatnonzero(np.diff(events)>5)+1):
   if len(ev)==0:continue
   g0=cap[ev].copy();a=ud[ev-1].copy();b=uneg[ev-1].copy()
   cap[ev]=1.;ud[ev-1]=0;uneg[ev-1]=0
   g=sim(0);runs.append([m,r,"difesa",str(d[ev[0]].date()),str(d[ev[-1]].date()),len(ev),g,np.count_nonzero(actions)])
   cap[ev]=g0;ud[ev-1]=a;uneg[ev-1]=b
 np.savez_compressed(dst/f'X_{m}.npz',nav=nav,azioni=a0,r=ridx)
 print(m,'done',len(runs),'ordini',np.array(auditrows,dtype=object)[:,3].sum(),'attivazioni',np.count_nonzero(a0[:-1,0]),np.count_nonzero(a0[-1,0]),'diverse da B',np.count_nonzero(a0!=original_actions[:,6]),flush=True)
 return auditrows,runs
if __name__=='__main__':
 aud=[];om=[]
 for m in ['TR','USA','EU']:
  a,o=market(m);aud+=a;om+=o
 pd.DataFrame(aud,columns="area r sc ordini erroreNAV erroreFee ord34 stop34 fee34 azioni".split()).to_csv(dst/'audit.csv',index=False)
 pd.DataFrame(om,columns="area r tipo inizio fine sedute G azioni".split()).to_csv(dst/'omissioni.csv',index=False)
