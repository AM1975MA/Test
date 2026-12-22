"""Campione azionario senza selezione sull'esito. Stime e pubblicazione separate."""
from copertura import read,P,folder,hashlib
import numpy as np,pandas as pd
from pathlib import Path
out=Path('stock/out');out.mkdir(exist_ok=True)
def choose():
 df=pd.read_csv(P/'copertura.csv',keep_default_na=False,na_values=[''])
 assert df.ticker.is_unique and len(df)==1459 # ANT inizia dopo il limite del 2 novembre 2026
 # CHRD comprende i titoli precedenti e successivi alla ristrutturazione
 # di Oasis Petroleum del 2020. Non sono un investimento continuo.
 u=df[df.validi & (df.ticker!='CHRD')].sort_values(['mediana23','ticker'],ascending=[False,True]).drop_duplicates('societa').copy()
 assert u.prima.min()==1006 and len(u)>=1000
 u['ordineSettore']=u.groupby('Sector').cumcount()
 u=u.sort_values(['ordineSettore','Sector']).iloc[:1000].sort_values('ticker')
 assert u.societa.is_unique
 return u
def run():
 u=choose()
 d,t,m,ok=read(u.ticker)
 assert (u.ticker.values==t).all() and len(t)==1000 and d.is_monotonic_increasing
 assert ok[d<'2024'].all()
 adj=m['adj_close']/m['close']
 quotes={k:np.where(ok,m[col]*adj,np.nan) for k,col in zip('OHL',['open','high','low'])}
 quotes['C']=np.where(ok,m['adj_close'],np.nan);quotes['volume']=np.where(ok,m['volume'],np.nan)
 assert np.nanmin(quotes['L'])>0
 ticks=np.array(t,dtype='U'); sec=np.array(u.Sector,dtype='U')
 np.savez_compressed(P/'prezzi.npz',dates=d.to_numpy(),tickers=ticks,sector=sec,**quotes)
 u[['ticker','Sector','nomefile']].rename(columns={'Sector':'settore','nomefile':'sha256_parquet'}).to_csv(out/'universo.csv',index=False)
 u.groupby('Sector').size().rename('azioni').to_csv(out/'settori.csv')
 print('Nomi, date, barre valide e mancanti',len(t),len(d),ok.sum(),(~ok).sum())
 print(u.groupby('Sector').size())
 print('Assenze',[(str(d[i].date()),t[j]) for i,j in zip(*np.where(~ok))][:30])
 x=pd.DataFrame(quotes['C'],index=d,columns=t).pct_change(fill_method=None)
 print('Estremi',np.nanmin(x.values),np.nanmax(x.values))
if __name__=='__main__':run()
