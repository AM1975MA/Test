"""Additional descriptive checks after the primary score. No selection of parameters."""
import numpy as np,pandas as pd
from score import ba
rows=[]
for m in ('TR','USA','EU'):
 for k in (20,10,5):
  a=np.load(f'et172/{m}{k}.npy',mmap_mode='r')
  p=np.load(f'final/pred{m}{k}.npy',mmap_mode='r')
  f=np.load(f'final/meta{m}.npz');family=f['family'];d=a[:,1].astype(int);d-=d.min()
  j=a[:,0].astype(int)-24;y=np.expm1(a[:,8]);ok=np.isfinite(y)&(y!=0);ex=ok&(abs(y)>=.03)
  high=np.zeros(len(y),bool)
  starts=np.r_[0,np.flatnonzero(np.diff(d))+1]
  for l,h in zip(starts,np.r_[starts[1:],len(d)]):
   high[l+np.argsort(-p[l:h,9],kind='stable')[:int(np.ceil((h-l)*.1))]]=True
  for s,u in [('tutti',ok),('estremi',ex),('primo',ex&f['first']),('F7',ex&f['first']&f['f7']),('decile',ex&high),('ogni_k',ex&(d%k==0)),('mercato+',ex&(a[:,14]>=0)),('mercato-',ex&(a[:,14]<0))]:
   day=d[u];key=day*(family.max()+1)+family[u]
   v=1/np.bincount(key)[key];w=v/np.bincount(day,v)[day]
   b=y[u]>0;up=a[u,11]>=0
   mo=np.column_stack([np.bincount(j[u],w*t,minlength=34) for t in (b&up,b,~b&~up,~b)])
   tp,pp,tn,nn=mo.sum(0);avg=ba(mo.sum(0))
   z=[]
   for length in (3,6):
    rng=np.random.default_rng(17204)
    ids=((rng.integers(34,size=(5000,int(np.ceil(34/length)),1))+np.arange(length))%34).reshape(5000,-1)[:,:34]
    sims=ba(mo[ids].sum(1));z.extend(np.quantile(sims,[.025,.975]))
   influence=avg-ba(mo.sum(0)-mo)
   rows.append([m,k,s,u.sum(),len(np.unique(day)),tp/pp if pp else np.nan,tn/nn if nn else np.nan,avg,*z,ba(mo[np.argsort(influence)[:-3]].sum(0))])
pd.DataFrame(rows,columns='m k sample n days TPR TNR BA low3 high3 low6 high6 minus3'.split()).to_csv('prova/residuo.csv',index=False,float_format='%.8f')

