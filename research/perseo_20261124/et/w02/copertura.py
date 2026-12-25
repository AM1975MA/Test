from pathlib import Path
import numpy as np,pandas as pd
W=Path('W02')
sig=pd.read_csv(W/'segnali.csv')
rows=[];out=[]
for m in ['TR','EU','USA']:
 t=np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz');d=pd.DatetimeIndex(t['dates']);z=pd.DataFrame({k:np.isfinite(t[k]).sum(1) for k in ['open','close']},index=d).loc['2020':'2026-11-02']
 if m=='TR':
  b=np.load('conto_TR/barre.npz')['raw']
  z['aperture_nominali']=((b[:,:,0]>0)&(b[:,:,7]==1)).sum(1)
 for day in z.index[z.close<.6*z.close.rolling(20,min_periods=5).median().shift()]:
  uses=len(sig[(sig.area==m)&(sig.tipo=='N')&(sig.noto==str(day.date()))])
  rows.append([m,day,*z.loc[day,['open','close']],(z.at[day,'aperture_nominali'] if m=='TR' else None),uses])
 for k in ['N','NR','M','R']:
  tag=m+k
  nav=pd.read_csv(next((W/'lean/out').glob('*_'+tag+'.csv')),parse_dates=['date'])
  if m=='TR':
   for l in [tag,'UA'+k]+(['UACpost'] if k=='N' else []):
    path=next((W/'lean/out').glob('*_'+l+'.csv'))
    cal=pd.read_csv(path,parse_dates=['date']).date;f=pd.read_csv(path.with_suffix('.fills'));j=z.index.get_indexer(cal.iloc[f.day])
    assert (j>=0).all()
    bars=b[j,f.id.to_numpy()]
    out.append([l,len(j),sum(bars[:,7]!=1),sum(bars[:,0]<=0),sum(abs(f.quantity.values)>np.nan_to_num(bars[:,4])+1.e-7),sum(z.aperture_nominali.iloc[j]<100)])
a=pd.DataFrame(rows,columns='area data aperture chiusure nominali_TR segnali_N_da_questa_chiusura'.split())
q=pd.DataFrame(out,columns='conto ordini senza_osservazione apertura_non_positiva oltre_volume nominali_sotto100'.split())
print(a.to_string(index=False),q.to_string(index=False),sep='\n')
a.to_csv(W/'copertura.csv',index=False);q.to_csv(W/'osservazioni.csv',index=False)
