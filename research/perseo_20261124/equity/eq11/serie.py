"""OLC108. Serie nominali per tutti i titoli nei piani, storia rettificata su tutto il catalogo."""
from pathlib import Path
import numpy as np,pandas as pd,zipfile,hashlib,sys
sys.path.insert(0,'.')
from prova.rettifiche import carica
T=Path('tmp11');T.mkdir(exist_ok=True)
q=np.load('tmp/prices_TR.npz');a=carica('TR')
days=pd.DatetimeIndex(q['dates']);hist=pd.DatetimeIndex(a['dates'])
names=q['tickers'][:-2];ix=hist.get_loc(days[0]);end=hist.get_loc(days[-1])+1
eq=np.testing.assert_array_equal
eq(hist[ix:end],days);eq(a['names'],names)
eq(a['close'][hist.get_indexer(q['calendar'])],q['close'])
p=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[names]
z=np.load('tmp201/piani_TR.npz')
used=np.union1d(z['ids'][:91],np.load('tmp201/coppie_TR_0.npz')['D'][:91,:,:2].astype(int));used=used[used<len(names)]
src=next(Path('archive').glob('OLC108*.zip'))
with src.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='ab1909b7e58d949615e2c586971bc46906b9fdec00b09ed0429e7a228f234ee5'
bars=[];cols=['open','low','high','close','volume','dividend','split_ratio','observed']
with zipfile.ZipFile(src) as arc:
 avail=np.array(['OLC108/data/prices/'+s+'.csv.gz' in arc.NameToInfo for s in p.symbol])
 assert avail[used].all()
 for i in used:
  b=pd.read_csv(arc.open('OLC108/data/prices/'+p.iloc[i].symbol+'.csv.gz'),compression='gzip',parse_dates=['date'],index_col='date')
  assert b.index.is_unique and b.index.is_monotonic_increasing
  assert (b.loc[days[0]:days[-1],'split_ratio']==1).all()
  bars.append(b.reindex(hist[:end])[cols].to_numpy(float))
raw=np.stack(bars,1)
prev=np.load('tmp201/olc.npz');j=np.intersect1d(prev['ids'],used)
eq(raw[ix:,np.searchsorted(used,j)],prev['raw'][:,np.searchsorted(prev['ids'],j)])
op,low,high,cl,vol,div,split,obs=np.moveaxis(raw,2,0)
valid=(obs==1)&(vol>0)&(low>0)&(high>=low)&(cl>0)&(op>0)&(op<=high+1e-6)&(op>=low-1e-6)
pc=pd.DataFrame(np.where(valid,cl,np.nan)).ffill().shift().to_numpy()[ix:]
med=pd.DataFrame(np.where(valid,vol,0)).rolling(20).median().shift().fillna(0).to_numpy()[ix:]
rows=[]
for year in range(2019,2027):
 test=(hist[:end].year==year);cv=np.isfinite(a['close'][:end][test]);valid_y=valid[test]
 rows.append([year,test.sum(),cv.any(0).sum(),(cv.sum(0)>=100).sum(),cv.sum(),valid_y.any(0).sum(),valid_y.sum()])
df=pd.DataFrame(rows,columns='anno sedute serie_con_dati serie_100_sedute chiusure serie_nominali_con_dati barre_nominali'.split())
df.to_csv('eq11/copertura.csv',index=False)
print(df.to_string(index=False),len(used),len(j),avail.sum(),ix)
np.savez_compressed(T/'olc.npz',ids=used,raw=raw[ix:],med=med,pc=pc,dates=days.values)
pd.DataFrame(dict(isin=names,symbol=p.symbol.values,nominale=avail,usato=np.isin(np.arange(len(names)),used),osservazioni=np.isfinite(a['close'][ix:end]).sum(0))).to_csv(T/'copertura.csv',index=False)
