"""Dalla radice del laboratorio ET190. Congela i piani e i soli avvisi O_7 già stimati."""
from pathlib import Path
import sys,hashlib
home=Path(__file__).resolve().parent
sys.path.insert(0,str(home.parent/'et188'))
from conti import *
dest=home.parent/'tmp192';dest.mkdir(exist_ok=True)
def coeff(q,idx,ids,cash,first):
 fac=np.ones(len(idx));counts=np.zeros(len(idx),int)
 for j,k in enumerate(idx):
  if k<first:continue
  rows=np.arange(k-64,k)[:,None];col=ids[j]
  assert rows.max()<k
  fac[j]=0
  if (col>=cash).any():continue
  p=np.where(q['low_observed'][rows,col],q['C'][rows,col],np.nan)
  u=np.diff(np.log(p),axis=0);u=u[np.isfinite(u).all(axis=1)]
  counts[j]=len(u)
  if len(u)>=42:
   a,b=u.std(axis=0,ddof=1)
   if a>0:fac[j]=min(1.,b/a)
 return fac,counts
def prepare(m):
 z=market(m);n=z.n
 ref=np.load(TEMP/f'conti_{m}.npz');ks=ref['k'];A=ref['avvisi'];v=ref['y']
 assert np.array_equal(ref['r'],IR) and list(ref['scenari'])==SC and list(ref['modes'])==modes and list(ref['names'])==names
 labels=['UNICA','F7','E14','E0013','DIN']
 prev=np.load(root/f'tmp190/conti_{m}.npz')
 assert list(prev['labels'][:6])==labels+['UNICA+O_7']
 assert np.array_equal(prev['r'],IR)
 frozen=[];first=z.months[24];jj=z.ix>=first
 for j,r in enumerate(IR):
  goal={k:(t,ids,w) for k,t,ids,w in goals(m,r) if k in labels}
  t,i3,x3=goal['E0013'];_,i4,x4=goal['E14']
  assert np.array_equal(i3,i4)
  lam,support=coeff(z.q,z.ix,t.ids,z.cash,first)
  # Verifica formale del peso modulato prima delle uscite contro la combinazione dopo TRAIL.
  base=t.info[:,1];delta=np.where((base>.500001)&z.test,(1-base)*np.array([0,0,1,3])[t.info[:,2].astype(int)]*.25,0.)
  u=NS(**vars(t));u.info=t.info.copy();u.info[:,1]=base+lam*delta
  ii,xx=run(u,'E0000',output=True)
  assert np.array_equal(ii,i3)
  ld=lam[(np.searchsorted(z.ix,np.arange(n),side='right')-1).clip(min=0)]
  np.testing.assert_allclose(xx,x4+(x3-x4)*ld[:,None],atol=2e-15,rtol=0)
  assert np.array_equal(xx[:first],x3[:first])
  alerts=np.zeros((2,n),np.int32)
  for b,k in enumerate(['UNICA','DIN']):alerts[b,ks]=A[j,names.index(k),modes.index('O_7')]
  assert not alerts[:,:first].any() and not alerts[:,z.ix].any()
  y0=np.stack([v[j,names.index(k),h] for k,h in [(k,0) for k in labels]+[('UNICA',15),('DIN',15)]])
  frozen.append((np.stack([goal[k][1] for k in labels]),np.stack([goal[k][2] for k in labels]),np.stack([goal[k][0].mode for k in labels]),alerts,lam,support,delta,t.ids,xx,y0))
 d=dict(zip('ids w mode alert lam valid delta pair D expected'.split(),map(np.stack,zip(*frozen))))
 np.testing.assert_array_equal(prev['y'][:,:6],d['expected'][:,:6])
 d['hash_nav']=hashlib.sha256(prev['nav'][:,:6].tobytes()).hexdigest()
 f=prev['fills'];sizes=prev['sizes'].astype(int)
 d['hash_fills']=hashlib.sha256(b''.join(f[p:p+s].tobytes() for i,(p,s) in enumerate(zip(np.r_[0,sizes.cumsum()[:-1]],sizes)) if i%32<24)).hexdigest()
 np.savez_compressed(dest/f'piani_{m}.npz',**d,ix=z.ix,mesi=z.months,r=IR,ks=ks)
 print(m,'congelato',flush=True)
if __name__=='__main__':
 setup()
 for m in ['TR','USA','EU']:prepare(m)
