from pathlib import Path
import numpy as np,pandas as pd
D=Path('et171')
rows=[]
for m in ['USA','EU','TR']:
 a=np.load(D/f'pred_{m}.npz')['a'];b=np.load(f'et170/pred_{m}.npz')['a']
 assert np.allclose(a[:,:12],b[:,:12],equal_nan=True)
 j,d,i,w,y,r,e=a[:,:7].T
 ok=np.isfinite(r);hot=ok&(abs(y)>=.03)&(r>=1.5)&(e>=.7)
 del b
 df=pd.read_csv(D/f'train_{m}.csv')
 assert (df['last']<df.start).all()
 for l in range(1,len(df)):
  mask=(d+4>=df.start.iloc[l-1])&(d+4<df.start.iloc[l])
  if l>=2:
   assert (mask&hot).sum()==df.events.iloc[l]-df.events.iloc[l-1]
   assert (mask&ok).sum()==df.n.iloc[l]-df.n.iloc[l-1]
 idx=np.r_[0,np.flatnonzero(np.diff(d))+1,len(d)]
 alarm=np.zeros(len(y),bool);spaced=alarm.copy();last={}
 for l,h in zip(idx,idx[1:]):
  q=np.argsort(-a[l:h,26],kind='stable')[:int(np.ceil((h-l)*.1))]+l
  alarm[q]=True
  for t in q:
   if d[t]-last.get(i[t],-10)>=5:
    spaced[t]=True;last[i[t]]=d[t]
 pred=a[:,31]>=a[:,30]
 for key,z in [('alarms',alarm),('spaced',spaced),('veto',alarm&~pred&(w>0)),('retained',(w>0)&~(alarm&~pred))]:
  t=z&ok;rise=t&(y>0);fall=t&(y<0)
  rows.append([m,key,t.sum(),(t&hot).sum(),(y[t]>=.03).sum(),(y[t]<=-.03).sum(),(rise&hot).sum(),(fall&hot).sum(),(pred[rise].mean()+(~pred[fall]).mean())/2])
pd.DataFrame(rows,columns='m subset n hits up3 down3 rise fall ba'.split()).to_csv(D/'check.csv',index=False)
