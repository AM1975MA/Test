import sys
sys.path.insert(0,'et166')
from data import prices
import pandas as pd,numpy as np
from pathlib import Path
D=Path('et168');rows=[]
for m in ['USA','EU','TR']:
 dates,names,o,c,v=prices(m)
 a=np.load(D/f'pred_{m}.npz')['a'];r=np.load(D/f'ranks_{m}.npz')['ranks']
 j,d,i,w,y,peak=a[:,:6].T;d=d.astype(int);i=i.astype(int)
 ok=np.isfinite(y);hold=abs(y)<=.003;op=w>0
 daily=np.stack([c[np.minimum(d+k,len(c)-1),i]/o[d,i]-1 for k in range(5)])
 assert np.allclose(daily[-1,ok],y[ok]) and np.allclose(daily[:,ok].max(0),peak[ok])
 flat=np.max(abs(daily),0)<=.003
 N=np.bincount(d)[d]
 df=pd.read_csv(D/'filters.csv').query('m==@m')
 prior=pd.read_csv(f'et167/legs_{m}.csv').query("model=='context'")
 assert len(prior)==op.sum() and np.allclose(np.sort(prior.held),np.sort(y[op]),equal_nan=True)
 for model,rank in zip(['context','vol','full'],r.T):
  for pct in [10,20,30]:
   z=rank<np.ceil(N*pct/100)
   s=df.query('model==@model and pct==@pct').iloc[0]
   ix=z&ok
   assert s.n==ix.sum() and s.hold==hold[ix].sum() and s.up3==(y[ix]>=.03).sum()
   assert (s.up3==df.query("model==@model and pct==@pct").up3.iloc[0])
   if pct==20:
    for t,b in zip(np.unique(d),np.split(np.arange(len(d)),np.where(np.diff(d))[0]+1)):
     assert np.array_equal(np.sort(rank[b]),np.arange(len(b)))
   rows.append([m,model,pct,flat[ok].mean(),flat[ix].mean(),flat[ix].sum()/flat[ok].sum(),op.sum(),(ok&op).sum(),hold[op].sum(),(op&z).sum(),(op&z&(y>=.03)).sum(),(op&z&hold).sum(),((rank[op]+1)/N[op]).min(),(~ok&z).sum()])
pd.DataFrame(rows,columns='m model pct basepath selectedpath recallpath op valid neutral cut missed caught minrank missing'.split()).to_csv(D/'check.csv',index=False,float_format='%.7g')
