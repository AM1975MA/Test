"""Audit preliminare del bacino di titoli USA. Nessun rendimento di strategia."""
from scarica import pool,P,folder,revision
from pathlib import Path
import numpy as np,pandas as pd,duckdb,hashlib
def read(ticks=None):
 d=pd.DatetimeIndex(pd.read_csv('stock/out/calendario.csv',parse_dates=['data']).data)
 assert len(d)==1718 and d.is_unique and d.is_monotonic_increasing
 paths=[str(folder/(t+'.parquet')) for t in ticks] if ticks is not None else sorted(str(x) for x in folder.glob('*.parquet'))
 db=duckdb.connect(config={'threads':4})
 df=db.read_parquet(paths,filename=True).filter("date>='2020-01-02' and date<='2026-11-02'").df()
 df['ticker']=df.filename.str.rsplit('/',n=1).str[-1].str[:-8]
 df['date']=pd.to_datetime(df.date,format='%Y-%m-%d')
 assert not df.duplicated(['ticker','date']).any()
 extra=df.loc[~df.date.isin(d),'date'].unique();print('fuori calendario',extra[:10],len(extra),flush=True)
 df=df[df.date.isin(d)].copy()
 names=np.array(sorted(df.ticker.unique()))
 i=d.get_indexer(df.date);j=pd.Index(names).get_indexer(df.ticker)
 mats={}
 for k in ['open','high','low','close','adj_close','volume']:
  x=np.full((len(d),len(names)),np.nan);x[i,j]=df[k].to_numpy(dtype=float);mats[k]=x
 op,h,l,c,ac,vol=mats.values()
 ok=np.isfinite(op+h+l+c+ac+vol)&(l>0)&(ac>0)&(vol>0)&(op>=l-1.e-6)&(op<=h+1.e-6)&(c>=l-1.e-6)&(c<=h+1.e-6)
 return d,names,mats,ok
if __name__=='__main__':
 d,names,m,ok=read()
 a=pool().set_index('Ticker').reindex(names)
 pre=d<'2024'; test=~pre
 x=m['volume']*m['close']
 a['prima']=ok[pre].sum(0);a['prova']=ok[test].sum(0);a['finale']=ok[-1]
 a['completi']=ok.all(0);a['validi']=ok[pre].all(0)
 a['mediana23']=np.nanmedian(np.where(ok,x,np.nan)[d.year==2023],0)
 a['societa']=a.Name.str.replace(r' (?:CLASS|SERIES) [A-Z]$','',regex=True)
 a['nomefile']=[hashlib.sha256((folder/(s+'.parquet')).read_bytes()).hexdigest() for s in names]
 print(a.groupby('Sector')[['validi','completi']].sum())
 print(a[a.societa.duplicated(False)].societa.to_string())
 a.to_csv(P/'copertura.csv',index_label='ticker')
