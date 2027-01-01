from pathlib import Path
import numpy as np,pandas as pd,zipfile,io,hashlib
from hashlib import sha256
A=Path('../verify/ETF');out=Path('risultati');B=zipfile.ZipFile(A/'Perseo_F06.zip');G=zipfile.ZipFile(A/'Perseo_G7_archivio.zip')
def load(p):
 with np.load(p) as x:return dict(x)
def exp(y,g,n):
 j=np.r_[y['ix'],n,n+1][y[g+'_ids']]
 w=y[g+'_w']
 return j,w
table=[];agg=[];details=[]
for m in ("TR","USA","EU"):
 N=len(np.load(f'base109/{m}.npz')['names'])
 raw=B.read(f'run/{m}_piani.npz')
 assert Path(f'ricalcolo/{m}_piani.npz').read_bytes()==raw
 ar=load(io.BytesIO(raw))
 x=load(f'corretto/calc/{m}_piani.npz');old=load(f'storico/calc/{m}_piani.npz')
 assert x.keys()==ar.keys()
 for k in x:np.testing.assert_array_equal(x[k],ar[k],err_msg=m+k)
 d=pd.DatetimeIndex(x['days'])
 for g in ['FULL']+[f'{i:02}{c}' for i in range(1,16) for c in 'AB']:
  y=load(io.BytesIO(G.read(f'g7priv/{m}_{g}_piani.npz')))
  j,w=exp(x,g,N);ja,wa=exp(old,g,N)
  np.testing.assert_array_equal(j,y['Hj']);np.testing.assert_array_equal(w,y['Hw']);np.testing.assert_array_equal(y['Hq'],np.tile([1.,0.],(len(d),1)))
  diff=np.any(np.where(w>0,j,N)!=np.where(wa>0,ja,N),axis=1)
  swap=np.any(np.sort(np.where(w>0,j,N),1)!=np.sort(np.where(wa>0,ja,N),1),axis=1)
  dw=(w!=wa).any(axis=1)
  def dense(i,v):
   a=np.zeros((len(d),N+2));np.add.at(a,(np.arange(len(d))[:,None],i),v);return a
  gap=np.abs(dense(j,w)-dense(ja,wa)).max(1)
  delta=gap>1e-12
  mask=(w>0).any(1)
  table.append(dict(area=m,gruppo=g,stati=len(d),attivi=mask.sum(),nomi_pesi_diversi_G7=0,nomi_ordinati_diversi_F03=diff.sum(),insiemi_diversi_F03=swap.sum(),pesi_diversi_F03=dw.sum(),esposizioni_diverse_F03=delta.sum(),prima_variazione=str(d[delta][0].date()) if delta.any() else '',data_ultima=str(d[delta][-1].date()) if delta.any() else '',max_delta=gap.max()))
  if g=='FULL' and m=='TR':
   for k in np.flatnonzero(delta):details.append(dict(data=d[k].date(),variazione_massima=gap[k],cambio_insieme=swap[k]))
 agg.append(dict(area=m,dimensione=N,stati=len(d),array_identici=len(x),impronta_F06=sha256(raw).hexdigest(),identico_byte=raw==Path(f'corretto/calc/{m}_piani.npz').read_bytes()))
a=pd.DataFrame(table);a.to_csv(out/'confronto.csv',index=False);pd.DataFrame(agg).to_csv(out/'replica.csv',index=False);pd.DataFrame(details,columns=['data','variazione_massima','cambio_insieme']).to_csv('privati/scarti.csv',index=False)
print(a[a.gruppo=='FULL'].to_string(index=False));print(a.groupby('area').sum(numeric_only=True));print(a.stati.sum(),a.attivi.sum())
