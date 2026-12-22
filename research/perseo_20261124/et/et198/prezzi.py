from pathlib import Path
import numpy as np,pandas as pd,sys,zipfile,hashlib
T=Path('tmp198');T.mkdir(exist_ok=True)
path=Path('../input/OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip')
with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='ab1909b7e58d949615e2c586971bc46906b9fdec00b09ed0429e7a228f234ee5'
a=np.load('tmp192/piani_TR.npz');q=np.load('tmp/prices_TR.npz');start=a['mesi'][24];ids=a['ids'][:,[0,4],start:]
m=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[q['tickers'][:-2]]
fam=pd.read_csv('tmp/families_TR.csv')
assert np.array_equal(fam.ticker,m.index)
days=pd.DatetimeIndex(q['dates']);cols=['open','low','high','close','volume','dividend','split_ratio','observed']
use=np.unique(ids[ids<len(m)]);expand=np.flatnonzero(fam.family.isin(fam.family.iloc[use]))
if '--199' in sys.argv:
 ids=np.load(T/'piani_TR.npz')['ids'][:,[0,4],start:]
 use=np.union1d(use,ids[ids<len(m)]);expand=np.union1d(expand,use)
arr=[];ix=[];out=[]
with zipfile.ZipFile(path) as z:
 for j in expand:
  file='OLC108/data/prices/'+m.iloc[j].symbol+'.csv.gz'
  if file not in z.namelist():
   assert j not in use;out.append((j,'file'));continue
  a=pd.read_csv(z.open(file),compression='gzip',index_col='date',parse_dates=True)
  assert a.index.is_unique and a.index.is_monotonic_increasing
  if ((a.split_ratio!=1)&(a.index>=days[start])&(a.index<=days[-1])).any():
   assert j not in use,j
   out.append((j,'split'));continue
  arr.append(a.reindex(days)[cols].to_numpy(float));ix.append(j)
print(len(use),len(ix),out)
np.savez_compressed(T/'olc.npz',ids=ix,cols=cols,raw=np.stack(arr,1),dates=days.to_numpy())
