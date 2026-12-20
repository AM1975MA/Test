"""Fascicolo ET179. Dati di sviluppo solo da ET174."""
from pathlib import Path
import numpy as np,pandas as pd,hashlib
D=Path('et179');M=['USA','EU','TR'];KEY=['market','date','ticker']
RULES=['H01','H11','H21','K','N','R','M1','M2'];ARMS=['UNICA','F7']+RULES
def rd(p,**kw):return pd.read_csv(p,float_precision='round_trip',**kw)
def read(n):return rd(D/(n+'.csv'))
def join(n,ext='.csv'):return pd.concat([rd(D/(n+'_'+m+ext)) for m in M],ignore_index=True)
def save(t,name):
    extra=dict(compression={'method':'gzip','mtime':0}) if name.endswith('.gz') else {}
    pd.DataFrame(t).to_csv(D/name,index=False,**extra)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check(p):
    for line in Path(p).read_text().splitlines():
        sha,path=line.split('  ',1)
        if digest(path)!=sha:raise ValueError(path)
def calibrated(x,w,d):
    from scipy.optimize import isotonic_regression
    v=np.asarray(x,float);d=np.asarray(d,float)
    if w not in [0,.5,1] or d.shape!=(10,) or np.any(~np.isfinite(d)) or np.any(abs(d)>1):raise ValueError('stato')
    if not np.isfinite(v).all() or (v<0).any() or (v>1).any():raise ValueError('probabilità')
    centers=np.arange(10)/10+.05
    h=np.minimum(9,(v*10).astype(int))
    t=np.clip(isotonic_regression(centers+w*d).x,0.,1.)
    return np.clip(v+w*d[h],0.,1.),np.interp(v,np.r_[0,centers,1],np.r_[0,t,1])
