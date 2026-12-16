"""Configuration and lossless table I/O for ET76–78."""
from pathlib import Path
import numpy as np, pandas as pd
import sys, gzip, hashlib, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
H=Path(__file__).resolve().parent
P=H.parent
sys.path.insert(0,str(P/'et73'))
from base import M, K, old, engine, blocks
for folder in ('out','tables'):(H/folder).mkdir(exist_ok=True)
D=['MARGINE','DOPPIO','DUE']
N=['N_MARGINE','N_DOPPIO','NETTO']
CTRL=['UNICA','E14','NETTO','DUE','PARI']
RULES=CTRL+D[:2]+N[:2]
PAIRS=[('DOPPIO','DUE'),('MARGINE','DOPPIO'),('MARGINE','DUE')]+list(zip(D,N))
def rd(k,n=76):
    return pd.read_csv(P/f'et{n}/out/{k}.csv',float_precision='round_trip')
def save(v,k):
    pd.DataFrame(v).to_csv(H/f'out/{k}.csv',index=False,float_format='%.17g')
def pack(v,k):
    raw=v.to_csv(index=False,float_format='%.15g').encode()
    data=gzip.compress(raw,compresslevel=6,mtime=0)
    if len(data)>510000:
        z=len(v)//2
        pack(v.iloc[:z],k+'_a')
        pack(v.iloc[z:],k+'_b')
    else:(H/f'tables/{k}.csv.gz').write_bytes(data)
def pool(n=6):
    return ProcessPoolExecutor(n,mp_context=mp.get_context('fork'))
def frozen(m):
    return rd('choices').query('market==@m').sort_values('mi').reset_index(drop=True)
