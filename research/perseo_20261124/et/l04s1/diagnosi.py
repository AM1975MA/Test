import numpy as np,pandas as pd
from pathlib import Path
from score import rat,ba
out=Path('final')
def auc(z,s,p):
 # Tied predictions receive half credit. Mean over informative strata within day.
 df=pd.DataFrame({'z':z,'s':s,'p':p.astype(int)})
 df['r']=df.groupby('z').s.rank()
 u=df.p>0
 k=df[u].groupby('z').r.agg(['sum','size'])
 n=k['size'];b=df.groupby('z').size().reindex(n.index)-n
 v=((k['sum']-n*(n+1)*.5)/(n*b).replace(0,np.nan)).dropna()
 daily=v.groupby(v.index//10).mean()
 return daily
def run(m,k):
 a=np.load(f'et172/{m}{k}.npy',mmap_mode='r')
 p=np.load(out/f'pred{m}{k}.npy',mmap_mode='r')
 f=np.load(out/f'meta{m}.npz')['family']
 dates=pd.read_csv(f'et172/train_{m}.csv').query('k==@k').date.values
 y=np.expm1(a[:,8]);e=np.isfinite(y)&(abs(y)>=.03);pos=y[e]>0
 d=a[:,1].astype(int);d-=d.min()
 v=pd.Series(a[:,4]).groupby(d).rank(method='first').to_numpy()-1
 dec=(10*v/np.bincount(d)[d]).astype(int)
 ds=d[e];xf=f[e];key=ds*(xf.max()+1)+xf
 v=1/np.bincount(key)[key];w=v/np.bincount(ds,v)[ds]
 mo=a[e,0].astype(int)-24
 per=np.array([dates[i][:4] for i in mo])
 rows=[]
 for name,s,call in [('R',a[:,11],a[:,11]>=0),('GR',a[:,10]+a[:,11],a[:,10]+a[:,11]>=0)]+[(n,p[:,i],p[:,i]>.5) for i,n in enumerate('ABC',3)]:
  u=call[e];t=s[e];au=auc(ds*10,t,pos);ac=auc(ds*10+dec[e],t,pos)
  for label,idx in [('total',np.ones(len(mo),bool))]+[(y,per==y) for y in np.unique(per)]+[(date,mo==j) for j,date in enumerate(dates)]:
   def values(x):
    pp=x[pos].sum();nn=x[~pos].sum();tp=x[pos&u].sum();tn=x[~pos&~u].sum()
    return [rat(tp,pp),rat(tn,nn),ba(np.array([tp,pp,tn,nn]))]
   days=np.unique(ds[idx]);r=au.reindex(days);b=ac.reindex(days)
   rows.append([m,k,name,label,idx.sum(),*values(w*idx),*values(idx),r.mean(),r.count(),b.mean(),b.count()])
 return rows
res=[]
for m in ('TR','EU','USA'):
 for k in (20,10,5):res.extend(run(m,k))
pd.DataFrame(res,columns='m k model period n TPR TNR BA rawTPR rawTNR rawBA auc days auc_vol days_vol'.split()).to_csv('prova/diagnosi.csv',index=False,float_format='%.8f')

