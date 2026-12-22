"""Esportazione minimale dei campi OLC108. Salva solo il sottogruppo necessario alla replica del conto."""
from esegui import *
import zipfile,hashlib
def build():
 path=R.parent/'input'/'OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip'
 with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='ab1909b7e58d949615e2c586971bc46906b9fdec00b09ed0429e7a228f234ee5'
 a=np.load(R/'tmp192/piani_TR.npz');q=np.load(R/'tmp/prices_TR.npz');start=a['mesi'][24];ids=a['ids'][:,[0,1,4],start:]
 m=pd.read_csv(R/'inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[q['tickers'][:-2]]
 days=pd.DatetimeIndex(q['dates']);cols=['open','low','high','close','volume','dividend','split_ratio','observed']
 use=np.unique(ids[ids<len(m)]);arr=[]
 with zipfile.ZipFile(path) as z:
  for j in use:
   file='OLC108/data/prices/'+m.iloc[j].symbol+'.csv.gz'
   a=pd.read_csv(z.open(file),compression='gzip',index_col='date',parse_dates=True)
   assert a.index.is_unique and a.index.is_monotonic_increasing
   assert not ((a.split_ratio!=1)&(a.index>=days[start])&(a.index<=days[-1])).any()
   arr.append(a.reindex(days)[cols].to_numpy(float))
 np.savez_compressed(T/'olc.npz',ids=use,cols=cols,raw=np.stack(arr,1),dates=days.to_numpy())
 print(len(use))
if __name__=='__main__':build()
