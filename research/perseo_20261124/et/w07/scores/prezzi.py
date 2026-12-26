"""Verifica indipendente delle etichette archiviate su ingressi e uscite effettivi."""
from modello import *
from paths19 import PANELS
out=[]
for m in ['TR','EU','USA']:
 if m=='TR':
  z=np.load(DATA/'TR1846_OHLCV.npz');o=pd.DataFrame(z['O'],index=pd.DatetimeIndex(z['dates']),columns=z['names'])
 else:o=load(PANELS/f'{m}_OPEN.pkl')
 for t in ['HYBRID','COMPACT']:
  a=load(DATA/f'{m}_{t}.pkl')
  for h in [21,42,63]:
   f=a[a[f'fwd_ret_{h}'].notna()]
   ti=o.columns.get_indexer(f.ticker);i=o.index.get_indexer(f.entry_date);j=o.index.get_indexer(f[f'exit_date_{h}'])
   assert (ti>=0).all() and (i>=0).all() and (j>i).all() and (f.signal_date<f.entry_date).all()
   y=o.values[j,ti]/o.values[i,ti]-1
   delta=np.abs(y-f[f'fwd_ret_{h}'].values)
   out.append([m,t,h,len(f),np.nanmax(delta),sum(~(delta<1e-10))]);print(out[-1],flush=True)
pd.DataFrame(out,columns='area dati sedute righe errore errori'.split()).to_csv(P/'etichette.csv',index=False)
