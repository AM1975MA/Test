"""Da lab, python stock/ripristina.py. Scarica solo le 1.000 serie, con verifica SHA."""
from pathlib import Path
import pandas as pd,numpy as np,sys,hashlib,subprocess
from copertura import read,P,folder
u=pd.read_csv('stock/out/universo.csv',keep_default_na=False)
assert len(u)==1000 and u.ticker.is_unique
subprocess.run([sys.executable,'stock/scarica.py',*u.ticker],check=True)
for t,h in zip(u.ticker,u.sha256_parquet):
 assert hashlib.sha256((folder/(t+'.parquet')).read_bytes()).hexdigest()==h,t
d,t,m,ok=read(u.ticker)
assert (u.ticker.values==t).all() and len(t)==1000 and len(d)==1718
adj=m['adj_close']/m['close']
quotes={k:np.where(ok,m[col]*adj,np.nan) for k,col in zip('OHL',['open','high','low'])}
quotes['C']=np.where(ok,m['adj_close'],np.nan);quotes['volume']=np.where(ok,m['volume'],np.nan)
np.savez_compressed(P/'prezzi.npz',dates=d.to_numpy(),tickers=np.array(t,dtype='U'),sector=np.array(u.settore,dtype='U'),**quotes)
print('Serie verificate',len(t),'barre utilizzabili',ok.sum())
