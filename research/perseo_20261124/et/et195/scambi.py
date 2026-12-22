"""Stessa calibrazione F7 di ET182, filtrando un’area alla volta."""
from base195 import *
sys.path.insert(0,str(R/'et182'))
import swap as f
import multiprocessing as mp
N=len(idx);K=len(sectors)
def calc(job):
 m,h=job;s=raw[m];s.mask=np.vstack((A[m][0,-1],A[m][h]))
 s.available=(s.mask[:,s.origin.clip(min=0)]&(s.origin>=0)).all(axis=2)
 s.status=np.full(s.available.shape,'NO_M6',object)
 s.swaps=np.full((*s.available.shape,2),-1,dtype=np.int64)
 q=pd.concat([base[b] if m!=b else f.proposals(s,fore) for b in f.syn.M],ignore_index=True)
 p=f.calibrate(q);f.guard(s,p[(p.market==m)&(p.replica>0)])
 x=s.swaps[1:]
 if not h:np.testing.assert_array_equal(x,np.load(R/f'tmp/swap_{m}.npy')[idx])
 i,j=np.where(x[:,:,0]>=0)
 assert s.mask[1:][i[:,None],x[i,j]].all()
 print('F7',m,sectors[h],len(i),flush=True)
 return m,h,x
if __name__=='__main__':
 plans=pd.read_csv(R/'et12/dati/piani.csv',parse_dates=['date','known'])
 fore=f.syn.source();raw={m:f.inputs(m,plans) for m in areas};A={m:masks(m) for m in areas};base={}
 for m,s in raw.items():
  keep=np.r_[0,idx];s.mask=s.mask[keep];np.testing.assert_array_equal(s.mask[1:],A[m][0]);s.available=s.available[keep];s.status=s.status[keep]
  base[m]=f.proposals(s,fore)
 jobs=[(m,h) for h,k in enumerate(sectors) for m in areas[::-1] if not h or drop(m,k).any()]
 data={}
 with mp.get_context('fork').Pool(6) as pool:
  for m,h,v in pool.imap_unordered(calc,jobs):data[m,h]=v
 for m in areas:np.save(T/f'scambi_{m}.npy',np.stack([data.get((m,h),data[m,0]) for h in range(K)]))
