"""Shared readers; ET64/ET67/ET70 are immutable."""
from pathlib import Path
import numpy as np
import pandas as pd
import sys, gzip, os
H=Path(__file__).resolve().parent
P=H.parent
sys.path.insert(0,str(P/'et67'))
import tools67 as old
from shared import M, blocks, engine
K=['market','mi','month','date']
O=H/'out'
T=H/'tables'
for folder in [O,T]:folder.mkdir(exist_ok=True)
def get(k,n=73):
    return pd.read_csv(P/f'et{n}/out/{k}.csv',float_precision='round_trip')
def save(z,k):
    pd.DataFrame(z).to_csv(O/(k+'.csv'),index=False,float_format='%.17g')
def pack(z,k):
    raw=z.to_csv(index=False,float_format='%.15g').encode()
    data=gzip.compress(raw,compresslevel=6,mtime=0)
    if len(data)>550000:
        a=len(z)//2
        pack(z.iloc[:a],k+'_a')
        pack(z.iloc[a:],k+'_b')
    else:(T/(k+'.csv.gz')).write_bytes(data)
