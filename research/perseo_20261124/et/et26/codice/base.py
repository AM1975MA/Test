import sys,os,ctypes
from pathlib import Path
import numpy as np,pandas as pd
ROOT,IN24,IN25,OUT=map(Path,sys.argv[1:5])
RES=Path('risultati')
MK=['USA','EU','TR']
MO=pd.period_range('2022-01','2026-10',freq='M')
def save(frame,path):
    frame.to_csv(path,index=False,float_format='%.10g',compression={'method':'gzip','mtime':0} if str(path).endswith('.gz') else None)
def raw(m):
    with np.load(ROOT/f'et20/dati/{m}.npz') as ar:
        d=pd.DatetimeIndex(ar['dates']);nm=pd.Index(ar['names'])
        c,o,v=(ar[x] for x in ('close','open','volume'))
        assert d.is_unique and d.is_monotonic_increasing and nm.is_unique
        return d,nm,np.where((o>0)&(c>0)&(v>0)&np.isfinite(c+o+v),c,np.nan)
models=[['P','V','R','A','L'],['L','M','X','Sem','Dur','Size','Cred','M1','X1','Caso']]
case={'XLK':'XSD','SPY':'Credito','XLF':'Durata','XLU':'Durata'}
def panel(m):
    with np.load(IN24/f'{m}_pannello.npz') as t:
        a={k:t[k] for k in ('i','j','mo','r1','r5','r10','r21','rM')}
        a['x']=np.column_stack([t['x'][:,:14],np.load(IN25/f'{m}_geo.npy',mmap_mode='r')[:,:3]])
    a['ix']=np.load(IN24/f'{m}_indici.npy')
    return a
