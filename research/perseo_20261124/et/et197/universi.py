import sys,numpy as np,pandas as pd
sys.path.insert(0,'et196')
from paniere import affidabili,scegli
z=np.load('tmp196/volumi.npz');days=pd.DatetimeIndex(z['dates']);v=z['valori'];c=z['codici'];f=z['famiglie']
s=pd.read_csv('tmp195/mappa_TR.csv')
assert np.array_equal(c,s.ticker) and s.settore.notna().all()
dates=days[~days.to_period('M').duplicated()]; dates=dates[dates>='2024']
assert len(dates)==34
ref=pd.read_csv('tmp196/paniere.csv')
labels=['A','B','C','D']+['E%03d'%j for j in range(1,91)]
mask=np.zeros((94,len(dates),len(c)),bool);mask[0]=1
priority=np.random.default_rng(197).random((90,len(c)))
med=[];eligible=[]
for t,d in enumerate(dates):
 k=days.get_loc(d);h=v[:k];ok=affidabili(h);assert ok[-1]
 h=h[ok];q=h[-60:]>0;seen=(h>0).any(0);eligible.append(seen)
 m=np.median(h[-20:],0);med.append(m)
 B=(q.sum(0)>=54)&(q[-20:].sum(0)>=18)&q[-1]&(m>=150000)
 mask[1,t]=B
 for j,allowed in [(2,seen),(3,B)]:
  a=np.flatnonzero(allowed);a=a[np.lexsort((c[a],-m[a]*(1+.2*mask[j,max(0,t-1),a])))]
  mask[j,t,a[~pd.Index(f[a]).duplicated()]]=1
 D=mask[3,t]
 assert set(c[D])==set(ref.loc[ref.data==str(d.date()),'ticker'])
 for sector in s.settore.unique():
  group=(s.settore==sector).to_numpy();pool=np.flatnonzero(group&seen);n=int((group&D).sum())
  pick=pool[priority[:,pool].argsort(1)[:,:n]]
  mask[4:,t][np.arange(90)[:,None],pick]=True
  assert (mask[4:,t][:,group].sum(1)==n).all()
assert (mask[4:].sum(2)==mask[3].sum(1)).all()
np.savez_compressed('tmp197/universi.npz',mask=mask,labels=labels,dates=dates.to_numpy(),med=med,eligible=eligible)
print(np.median(mask.sum(2),axis=1)[:5])
