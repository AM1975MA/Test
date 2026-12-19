import account as a
import numpy as np,pandas as pd
from data import prices
rows=[]
for m in ['USA','EU','TR']:
 a.m=m;a.setup(m)
 dates,names,*_=prices(m)
 z=np.load(a.D/f'{m}20.npy',mmap_mode='r')
 seq=a.plans[20]
 for code,cols in [(120,[11]),(220,[10,11])]:
  a.plans[code]=[]
  for start,(l,h,idx,neg) in zip(np.r_[0,np.flatnonzero(np.diff(z[:,0]))+1],seq):
   t=z[start:start+np.sum(z[start:,1]==z[start,1])]
   pos=names[t[:,2].astype(int)].get_indexer(a.pk.q['tickers'][idx])
   assert (pos>=0).all()
   a.plans[code].append((l,h,idx,t[pos][:,cols].sum(1)<0))
  for sc in ['base','cost']:rows.append(a.run((code,sc,-1)))
pd.DataFrame(rows,columns='m k sc seed cagr maxdd final err'.split()).to_csv(a.D/'extra.csv',index=False)
