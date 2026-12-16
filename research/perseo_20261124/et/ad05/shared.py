import os,sys,gzip
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,str(Path(os.environ["AD05_ROOT"])/'et35'))
import common as C
M=C.M
SC=C.SC+['intere','no_primo_stop']
MONTH=np.array(C.MONTH)
def save(x,path):
    f=pd.DataFrame(x)
    if path.endswith('.gz'):
        with open('tables/'+path,'wb') as h:
            with gzip.GzipFile(filename='',fileobj=h,mode='wb',mtime=0,compresslevel=6) as z:
                f.to_csv(z,index=False,float_format='%.15g')
    else:f.to_csv('out/'+path+'.csv',index=False,float_format='%.15g')
def get(p,prev=False):
    return pd.read_csv(('../ad04/' if prev else '')+('tables/'+p if p.endswith('.gz') else 'out/'+p+'.csv'),float_precision='round_trip')
def readall(p):
    return pd.concat([get(f'{p}_{m}.csv.gz') for m in M],ignore_index=True)
def reduced(c):
    t=c.original.copy()
    mask=c.ok&(c.v>.5)
    mask[-1]=False
    j=c.ids[mask,0]
    v=t[mask,j]/3
    t[mask,j]-=v
    t[mask,c.cash]+=v
    assert np.min(t)>-1e-10 and np.max(np.abs(t.sum(axis=1)-1))<1e-10
    return t
def keys(p,m):
    x=get(p,True)
    return x[x.market==m].set_index('month').loc[MONTH]
