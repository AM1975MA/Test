import os,sys,hashlib
from pathlib import Path
import numpy as np,pandas as pd
ROOT=Path(sys.argv[1])
OUT=Path(sys.argv[2])
RES=Path('risultati')
MK=['USA','EU','TR']
HOR=[1,5,10,21]
MONTHS=pd.period_range('2022-01','2026-10',freq='M')
Q=range(0,len(MONTHS),3)
def dati(m):
    with np.load(ROOT/f'et20/dati/{m}.npz') as raw:
        d=pd.DatetimeIndex(raw['dates'])
        nm=pd.Index(raw['names'])
        assert d.is_unique and nm.is_unique and d.is_monotonic_increasing
        c,o,v=[raw[k] for k in ('close','open','volume')]
        return d,nm,c,np.where(np.isfinite(o+v)&(o>0)&(v>0),o,np.nan)
def salva(t,file):
    t.to_csv(RES/file,index=False,float_format='%.10g',compression={'method':'gzip','mtime':0} if file.endswith('.gz') else None)
def carica(m):
    return {k:x for k,x in np.load(OUT/f'{m}_pannello.npz').items()}
def calendario(d):
    months=d.to_period('M')
    first=np.flatnonzero(~months.duplicated())
    nextm=np.full(len(d),-1)
    nextm[first[:-1]]=first[1:]
    return months.asi8-MONTHS[0].ordinal,nextm
