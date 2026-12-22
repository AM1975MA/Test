import sys
sys.path[:0]=['et195','et182']
from base195 import *
import filtro_f7 as f
T=R/'tmp197'
z=np.load(T/'universi.npz'); masks=z['mask'];dates=pd.DatetimeIndex(z['dates'])
plans=pd.read_csv(R/'et12/dati/piani.csv',parse_dates=['date','known'])
fore=f.syn.source();qs=[]
for m in areas:
 s=f.inputs(m,plans)
 assert (s.names==pd.read_csv(R/f'tmp/families_{m}.csv').ticker).all()
 nt=len(s.p);dyn=np.ones((94,nt,len(s.names)),bool)
 if m=='TR':
  mo=dates.searchsorted(s.p.date,side='right')-1
  assert (mo>=0).sum()==43
  dyn[:,mo>=0]=masks[:,mo[mo>=0]]
  np.save(T/'eventi.npy',dyn)
 s.mask=dyn;s.available=(np.take_along_axis(dyn,s.origin.clip(min=0)[None],2)&(s.origin>=0)).all(2)
 s.status=np.full(s.available.shape,'NO_M6',object)
 s.swaps=np.full((*s.available.shape,2),-1,dtype=np.int64)
 qs.append(f.proposals(s,fore))
p=f.calibrate(pd.concat(qs,ignore_index=True))
f.guard(s,p[(p.market=='TR')&((p.date>=dates[0])|(p.replica==0))])
s.swaps[:,mo<0]=s.swaps[0,mo<0]
np.testing.assert_array_equal(s.swaps[0],np.load(R/'tmp/swap_TR.npy')[0])
np.save(T/'scambi.npy',s.swaps);p.to_csv(T/'proposte.csv.gz',index=False)
print('scambi',np.sum(s.swaps[:,:,0]>=0))
