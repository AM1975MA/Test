"""Verifica separata dei saldi dalle transazioni esportate. Include distribuzioni e DD."""
import numpy as np,pandas as pd
from pathlib import Path
R=Path('eq13')
allrows=[]
for tag in 'AC':
 B=Path('esecuzione')/tag
 m=np.load(B/'segnali.npz')['m']
 a=np.load(B/'olc.npz');cols=a['ids']
 raw=a['raw'];op=raw[:,:,0];div=np.nan_to_num(raw[:,:,5])
 ok=(op>0)&np.isfinite(op)&(a['pc']>0)
 mark=pd.DataFrame(np.where(ok,op,np.nan)).ffill().fillna(1).to_numpy()
 loc=np.full(1850,-1,int);loc[cols]=np.arange(len(cols))
 for variant in [tag,tag+'M']+(['CR'] if tag=='C' else []):
  for c in 'PL':
   f=dict(np.load(R/(variant+'_'+c+'.npz')))
   ends=np.r_[0,np.cumsum(f['sizes'])]
   errs=[];dds=[]
   for j,(lo,hi) in enumerate(zip(ends,ends[1:])):
    k,i,qty,px,fee=[f[p][lo:hi] for p in ['day','id','qty','price','fee']]
    cash=10000-np.r_[0,np.bincount(k,qty*px+fee,minlength=len(mark)-1).cumsum()]
    val=cash.copy();paid=np.zeros_like(val)
    order=np.argsort(i,kind='stable')
    opening=np.r_[0,np.flatnonzero(np.diff(i[order]))+1,len(i)]
    # Si valorizzano soltanto i giorni di detenzione effettiva.
    for left,right in zip(opening,opening[1:]):
     z=order[left:right];h=k[z].astype(int)+1;u=loc[i[z[0]]]
     assert u>=0
     units=qty[z].cumsum()
     assert units.min()>=0
     for start,end,count in zip(h,np.r_[h[1:],len(val)],units):
      if count>0 and end>start:
       val[start:end]+=count*mark[start:end,u]
       paid[start:end]+=count*div[start:end,u]
    val+=paid.cumsum()
    errs.append(np.max(np.abs(val[m]-f['nav'][j])))
    dds.append(1-np.min(val/np.maximum.accumulate(val)))
   assert max(errs)<1e-6
   allrows.append([variant,c,len(dds),max(errs)])
   np.save('tmp12/dd_'+variant+c+'.npy',dds)
   print(allrows[-1],flush=True)
pd.DataFrame(allrows,columns=['variante','conto','conti','errore']).to_csv(R/'saldi.csv',index=False)
