import sys
sys.path.insert(0,'et166')
from data import prices
import pandas as pd,numpy as np
from pathlib import Path
D=Path('et170');rows=[]
for m in ['USA','EU','TR']:
 a=np.load(D/f'pred_{m}.npz')['a'];dates,names,o,c,v=prices(m)
 j,d,i,w,y,r,e,gap,night,intra,area,s=a[:,:12].T
 d=d.astype(int);i=i.astype(int)
 ok=np.isfinite(r);hot=(r>=1.5)&(e>=.7);up=y>0;buy=a[:,27]>=a[:,26]
 alarm=np.zeros(len(y),bool);spaced=alarm.copy();last={}
 edges=np.r_[0,np.flatnonzero(np.diff(d))+1,len(s)]
 c[c<=0]=np.nan
 z=np.diff(np.log(c),axis=0,prepend=np.nan)
 for l,h in zip(edges,edges[1:]):
  ix=np.arange(l,h);k=int(np.ceil((h-l)*.1))
  assert np.allclose(np.nanstd(z[d[l]-60:d[l],i[l:h]],axis=0,ddof=1)[ok[l:h]],s[l:h][ok[l:h]])
  alarm[ix[np.argsort(-a[l:h,22],kind='stable')[:k]]]=True
  for t in ix[alarm[ix]]:
   if d[t]-last.get(i[t],-10)>=5:
    spaced[t]=True;last[i[t]]=d[t]
 path=np.stack([c[np.minimum(d+k,len(c)-1),i]/o[d,i]-1 for k in range(5)])
 assert np.allclose(path.mean(0)[ok],area[ok]) and np.allclose(y[ok],path[-1,ok])
 def stats(name,b):
  b=b&ok&(y!=0)
  p=b&up;n=b&~up
  ba=(buy[p].mean()+(~buy[n]).mean())/2 if p.any() and n.any() else np.nan
  rows.append([m,name,b.sum(),hot[b].sum(),hot[b].mean(),up[b].mean(),ba,abs(y[b]).mean(),(y[b]>=.03).sum(),(y[b]<=-.03).sum(),buy[b].sum(),y[b&buy].mean(),y[b&~buy].mean()])
 stats('all',ok);stats('alert',alarm);stats('spaced',spaced)
 for x in [.001,.003,.005,.01]:
  stats('above'+str(x),alarm&(s>=x));stats('below'+str(x),alarm&(s<x))
 stats('large',alarm&(abs(y)>=.03));stats('tradable',alarm&(abs(y)>=.003))
 stats('large_hot',alarm&hot&(abs(y)>=.03))
 for k in range(3):stats(str(2024+k),alarm&(j>=24+12*k)&(j<36+12*k))
 if m=='USA':
  stats('ex_BIL_SHV',alarm&~names[i].isin(['BIL','SHV']))
  ix=np.flatnonzero(heat:=hot&alarm)
  print(pd.Series(names[i[ix]]).value_counts().head(8))
  for t in np.argsort(np.bincount(i[ix]))[-5:]:stats('ex_'+names[t],alarm&(i!=t))
pd.DataFrame(rows,columns='m subset n hits precision up ba absmean up3 down3 buys retbuy retsell'.split()).to_csv(D/'audit.csv',index=False,float_format='%.6g')
