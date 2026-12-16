"""Shared file conventions. The ET64 and ET67 inputs are read only."""
from pathlib import Path
import numpy as np,pandas as pd,os,sys,gzip
H=Path(__file__).resolve().parent
P=H.parent
sys.path.insert(0,str(P/'et67'))
import tools67 as old
from shared import engine,blocks,M
O=H/'out';T=H/'tables'
for folder in [O,T]:folder.mkdir(exist_ok=True)
K=['market','mi','month','date']
def save(v,k):
    pd.DataFrame(v).to_csv(O/(k+'.csv'),index=False,float_format='%.17g')
def get(k):
    return pd.read_csv(O/(k+'.csv'),float_precision='round_trip')
def pack(v,k):
    b=gzip.compress(v.to_csv(index=False,float_format='%.15g').encode(),compresslevel=6,mtime=0)
    if len(b)>570000:
        j=len(v)//2
        pack(v.iloc[:j],k+'_a');pack(v.iloc[j:],k+'_b')
    else:(T/(k+'.csv.gz')).write_bytes(b)
def packed(prefix,folder=T):return old.packed(prefix,folder)
