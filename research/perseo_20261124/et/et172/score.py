from pathlib import Path
import numpy as np,pandas as pd
D=Path('et172');rows=[];comp=[];bands=[];yr=[]
for m in ('USA','EU','TR'):
 train=pd.read_csv(D/f'train_{m}.csv')
 for k in (5,10,20):
  a=np.load(D/f'{m}{k}.npy')
  j,d,i,g,s,M,G,R,y,p,q,r,direct,market,pm,grp,pg=a.T
  t=train.query('k==@k')
  assert (t.trainETF.diff().dropna()>=0).all()
  for l in range(2,len(t)):
   begin=np.min(d[j==l+23]);end=np.min(d[j==l+24])
   assert t.trainETF.iloc[l]-t.trainETF.iloc[l-1]==np.sum((d+k-1>=begin)&(d+k-1<end)&np.isfinite(y))
  ok=np.isfinite(y)&(y!=0)
  event=ok&(abs(np.expm1(y))>=.03)
  rng=np.random.default_rng(172)
  boot=((rng.integers(34,size=(2000,12,1))+np.arange(3))%34).reshape(2000,-1)[:,:34]
  def counts(mask):return np.bincount(j[mask].astype(int)-24,minlength=34)
  def ba(u,actual,score):
   u=u&np.isfinite(actual)&(actual!=0)
   pos=u&(actual>0);neg=u&(actual<0);buy=score>=0
   A,B,C,E=[counts(x) for x in (pos&buy,pos,neg&~buy,neg)]
   def tot(x):return x[boot].sum(1)
   dist=.5*(tot(A)/np.maximum(1,tot(B))+tot(C)/np.maximum(1,tot(E)))
   return [u.sum(),pos.sum(),buy[u].mean(),.5*(A.sum()/B.sum()+C.sum()/E.sum()),*np.quantile(dist,[.025/9,1-.025/9])]
  first=np.r_[True,np.diff(d)!=0]
  group=np.zeros(len(y),bool);z=np.zeros(len(y),int)
  idx=np.r_[np.flatnonzero(first),len(y)]
  for b,(l,h) in enumerate(zip(idx,idx[1:])):
   group[l+np.unique(g[l:h],return_index=True)[1]]=True
   z[l:h]=10*b+np.argsort(np.argsort(s[l:h]))*10//(h-l)
  for key,sel,actual,pred in [('market',first,market,pm),('group',group,grp,pg),('residual',ok,R,r)]:
   comp.append([m,k,key,*ba(sel,actual,pred)])
  for name,score in [('full',p+q+r),('direct',direct),('noM',q+r),('noG',p+r),('noR',p+q),('M',p),('G',q),('R',r)]:
   for scope,u in [('all',ok),('large',event)]:
    rows.append([m,k,name,scope,*ba(u,y,score)])
   ix=z[event];true=(y[event]>0).astype(float);buy=(score[event]>=0).astype(float)
   rate=np.bincount(ix,weights=buy)/np.maximum(1,np.bincount(ix))
   expected=.5*(rate[ix][true>0].mean()+1-rate[ix][true==0].mean())
   actual=.5*(buy[true>0].mean()+1-buy[true==0].mean())
   bands.append([m,k,name,actual,expected,actual-expected])
  for b in range(3):
   u=event&(j>=24+12*b)&(j<36+12*b)
   yr.append([m,k,2024+b,*ba(u,y,p+q+r)])
for name,tab,cols in [('component',comp,'m k component'),('direction',rows,'m k model scope'),('annual',yr,'m k year'),('matched',bands,'m k model actual expected diff')]:
 if name!='matched':cols+=' n pos buy ba lo hi'
 pd.DataFrame(tab,columns=cols.split()).to_csv(D/(name+'.csv'),index=False,float_format='%.8g')
