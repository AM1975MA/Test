"""ET64–66. Reuse the frozen ET12/28/35 account in an isolated tree."""
from pathlib import Path
import numpy as np, pandas as pd, os, sys, gzip
H=Path(__file__).resolve().parent
P=H.parent
O=H/'out';T=H/'tables'
for folder in (O,T):folder.mkdir(exist_ok=True)
M=['USA','EU','TR']
SEED=641216
def engine():
    sys.path.insert(0,str(Path(os.environ['ET64_ROOT'])/'et35'))
    import common as c
    assert c.M==M and c.SC==['base','cost','lag','joint']
    return c
def save(z,k):
    pd.DataFrame(z).to_csv(O/(k+'.csv'),index=False,float_format='%.17g')
def get(k):
    return pd.read_csv(O/(k+'.csv'),float_precision='round_trip')
def pack(z,k):
    b=gzip.compress(z.to_csv(index=False,float_format='%.15g').encode(),compresslevel=6,mtime=0)
    if len(b)>570000:
        j=len(z)//2
        pack(z.iloc[:j],k+'_a');pack(z.iloc[j:],k+'_b')
    else:(T/(k+'.csv.gz')).write_bytes(b)
def blocks(rng,n,b,B):
    return ((rng.integers(n,size=(B,(n+b-1)//b,1))+np.arange(b))%n).reshape(B,-1)[:,:n]
