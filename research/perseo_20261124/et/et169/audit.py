import numpy as np,pandas as pd,sys
from pathlib import Path
sys.path.insert(0,'et166')
from data import prices
D=Path('et169')
out=[];episodes=[]
for m in ['USA','EU','TR']:
 a=np.load(D/f'pred_{m}.npz')['a'];dates,names,o,c,v=prices(m)
 j,d,i,w,y,r,s,past,long,first=a[:,:10].T
 d=d.astype(int);i=i.astype(int)
 c[c<=0]=np.nan
 z=np.diff(np.log(c),axis=0,prepend=np.nan)
 fut=np.stack([z[np.minimum(d+k,len(c)-1),i] for k in range(5)])
 ok=np.isfinite(r);hot=r>=2
 assert np.allclose(fut[:,ok].std(0,ddof=1)/s[ok],r[ok])
 assert np.allclose((c[np.minimum(d+4,len(c)-1),i]/o[d,i]-1)[ok],y[ok])
 sd=np.empty(len(s));alarm=np.zeros(len(s),bool);match=np.zeros(len(s))
 edges=np.r_[0,np.flatnonzero(np.diff(d))+1,len(s)]
 for l,h in zip(edges,edges[1:]):
  ix=np.arange(l,h);k=int(np.ceil((h-l)*.1))
  assert np.allclose(np.nanstd(z[d[l]-20:d[l],i[l:h]],axis=0,ddof=1)[ok[l:h]],s[l:h][ok[l:h]])
  q=z[d[l]-60:d[l],i[l:h]]
  sd[l:h]=np.where(np.isfinite(q).sum(0)>=48,np.nanstd(q,axis=0,ddof=1),np.nan)
  alarm[ix[np.argsort(-a[l:h,20],kind='stable')[:k]]]=True
  valid=ix[ok[ix]&(sd[ix]>1e-10)]
  rel=s[valid]/sd[valid]
  group=np.argsort(np.argsort(rel))*10//len(valid)
  match[valid]=(np.bincount(group,weights=alarm[valid])/np.bincount(group).clip(1))[group]
 valid=ok&(sd>1e-10)
 for name,b in [('all',valid),('alert',alarm&valid),('other',~alarm&valid)]:
  out.append([m,name,b.sum(),np.median(s[b]/sd[b]),hot[b].mean(),(long[b]>=2).mean(),(match[valid&hot].sum()/match.sum()),(long[b]>=1.5).mean(),(y[b]<0).mean(),(abs(y[b])>=.03).mean()])
 # Keep one alarm per ticker every five trading days, irrespective of label availability.
 last={};keep=[]
 for t in np.flatnonzero(alarm):
  if d[t]-last.get(i[t],-10)>=5:
   keep.append(t);last[i[t]]=d[t]
 b=np.zeros(len(s),bool);b[keep]=True
 for name,u in [('daily',alarm&ok),('spaced',b&ok)]:
  h=u&hot;days=np.bincount(d[h]);p=np.sort(days)[-5:].sum()/h.sum()
  episodes.append([m,name,u.sum(),h.sum(),hot[u].mean(),(first[h]>=2).sum(),(y[h]<0).mean(),(y[u]<0).mean(),p,(y[h]>=.03).sum(),(y[h]<=-.03).sum()])
pd.DataFrame(out,columns='m subset n median20_60 burst longburst matched20_60 longexpand down large'.split()).to_csv(D/'denominator.csv',index=False,float_format='%.8g')
pd.DataFrame(episodes,columns='m subset n hits precision late down_hit down_all five_dates up3 down3'.split()).to_csv(D/'spaced.csv',index=False,float_format='%.8g')
