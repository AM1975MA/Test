"""Separate sensitivity for equal notional requests, leaving original gap206 unchanged."""
from pathlib import Path
import subprocess,sys,ctypes
import pandas as pd
import numpy as np
sys.path.insert(0,'gap206')
import base as b
src=Path('gap206/motore.cpp').read_text()
assert src.count('if(a>amount &&')==1
src=src.replace('if(a>amount &&','if(a>amount+0.0000001 &&')
R=Path('results206')
(R/'ties.cpp').write_text(src)
subprocess.run('g++ -O3 -ffp-contract=off -fPIC -shared -std=c++17 results206/ties.cpp -o results206/ties.so'.split(),check=True)
fn=ctypes.CDLL('results206/ties.so').run_et196
fn.argtypes=b.fn.argtypes
fn.restype=b.fn.restype
b.fn=fn
rows=[]
for m in range(2,16,2):
    tag=f'X_{m}_stable'
    x,nav,f,_,_,cash=b.sim(m,model='X')
    rows.append(dict(tag=tag,attr='stable',**x))
    pd.DataFrame(dict(date=b.dates.strftime('%Y-%m-%d'),nav=nav,cash=cash)).to_csv(R/'py'/(tag+'.csv'),index=False)
    df=pd.DataFrame(f)
    df['isin']=b.names[f['id']]
    df.to_csv(R/'py'/(tag+'.fills'),index=False)
ref=pd.read_csv(R/'python.csv').query("attr!='stable'")
pd.concat([ref,pd.DataFrame(rows)]).to_csv(R/'python.csv',index=False)
