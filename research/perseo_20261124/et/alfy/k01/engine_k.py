from common_k import *
methods=['A','AP','M','MP','C','CP']
def ranked(x):
 return np.argsort(np.argsort(-x,axis=-1,kind='stable'),axis=-1,kind='stable')+1
def hier(signal,grp,adv,ids):
 # First liquid representative per group, then second etc.
 n=np.bincount(grp)
 strength=np.bincount(grp,weights=signal-signal.mean())/(n+3.)
 ix=np.lexsort((ids,-adv,grp))
 first=np.r_[True,np.diff(grp[ix])!=0]
 pos=np.arange(len(ix))
 order=np.empty_like(ix)
 order[ix]=pos-np.maximum.accumulate(np.where(first,pos,0))
 out=np.lexsort((ids,-adv,-strength[grp],order))
 return np.argsort(out)+1,strength[grp]
def stable(r,old,young):
 # Works with arrays (time recursion is outside the kernel).
 keep=old&((r<=20)|(young&(r<=30)))
 pick=ranked(np.where(keep,0,-r))<=10
 return pick,pick&~old
def select(w):
 # Only the passed signal section is visible. No target, price after t or exit quality.
 cols=['sid','asset','H','adv21','mix_resid','mom63','cluster_id']
 a=w[cols].reset_index(drop=True)
 ids,assets=pd.factorize(a.asset,sort=True)
 state=np.zeros((3,2,len(assets)),bool)
 z=np.zeros((len(a),len(methods)),bool);sc=np.empty(len(a));rc=np.empty(len(a),int)
 last=None
 for t,ix in sorted(a.groupby('sid',sort=True).indices.items()):
  if last is not None and t-last!=int(a.H.iloc[0]):state[:]=False
  last=t
  j=ids[ix];assert len(ix)>=10 and len(set(j))==len(ix)
  y=a.mix_resid.to_numpy()[ix];m=a.mom63.to_numpy()[ix]
  r,cs=hier(y,a.cluster_id.to_numpy()[ix],a.adv21.to_numpy()[ix],j)
  sc[ix]=cs;rc[ix]=r
  ranks=np.stack([ranked(y),ranked(m),r])
  z[ix,::2]=(ranks<=10).T
  pick,young=stable(ranks,state[:,0,:][:,j],state[:,1,:][:,j])
  z[ix,1::2]=pick.T
  state[:]=False;state[:,0,:][:,j]=pick;state[:,1,:][:,j]=young
  assert (pick.sum(1)==10).all()
 return z,sc,rc
def trades(a,k):
 x=a[a[k]].sort_values(['asset','sid']).copy()
 x['method']=k
 assert x.groupby('sid').size().eq(10).all()
 x['mark']=x.open_end/x.open_t1
 g=x.groupby('asset')
 prev=g.sid.shift(1).eq(x.sid-x.H);nxt=g.sid.shift(-1).eq(x.sid+x.H)
 old=g.mark.shift()
 entry=prev&g.exit.shift().eq(x.entry)&~g.early.shift(fill_value=False)&old.notna()&x.open_t1.notna()
 end=nxt&x.exit.eq(g.entry.shift(-1))&~x.early&x.mark.notna()&g.open_t1.shift(-1).notna()
 assert entry.sum()==end.sum()
 np.testing.assert_allclose(x.open_t1[entry],g.open_end.shift()[entry],rtol=1.e-9)
 x['change']=~prev
 x['broken']=prev&~entry
 x['buy']=cross(old.where(entry,0),1.)[1]
 x['sell']=cross(x.mark,end.astype(float))[0]
 x['tickets']=(x.buy>1.e-10).astype(int)+(x.sell>1.e-10).astype(int)
 x['volume']=x.buy+x.sell
 x['variable']=.5*x.volume*x.flex
 x['fee']=x.tickets*10.
 x['net']=x.gross-x.variable-x.fee
 assert not ((x.buy>1.e-10)&(g.sell.shift()>1.e-10)&entry).any()
 return x
