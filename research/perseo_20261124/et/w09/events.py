import pandas as pd,numpy as np
from pathlib import Path
out=Path('W09')
f=np.load(out/'ordini.npz')
rows=[]
for m in ['TR','USA','EU']:
 a=np.load('rebuild/corrected/'+m+'.npz');q=np.load('rebuild/grid_'+m+'d2.npz')
 days=pd.DatetimeIndex(q['dates']);names=q['tickers'];ix=pd.DatetimeIndex(a['dates']).get_indexer(days)
 op,high,low,vol=[a[k][ix] for k in ['open','high','low','volume']]
 for k in ['E0414','S11']:
  for sc in ['base','lag']:
   t=f[m+'_'+k+'_'+sc];i=t['day'];j=t['id']
   issues={'volume':~(vol[i,j]>0),'fuori':(op[i,j]<low[i,j]-1e-7)|(op[i,j]>high[i,j]+1e-7),'intervallo':~np.isfinite(low[i,j]+high[i,j])}
   for tag,flag in issues.items():
    for o in t[flag]:
     h,jj=o['day'],o['id']
     rows.append([m,k,sc,tag,days[h],names[jj],o['stop'],op[h,jj],low[h,jj],high[h,jj],vol[h,jj]])
pd.DataFrame(rows,columns='area modello scenario tipo data ticker stop apertura low high volume'.split()).to_csv(out/'anomalie.csv',index=False)
