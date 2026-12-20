"""Input bloccati, codici di decisione e utilità condivise."""
from pathlib import Path
import numpy as np,pandas as pd
D=Path('et178');M=['USA','EU','TR'];K=['m','plan','date'];START='2024-01-01';END='2026-11-02'
POL=['V','N','S','H','X','C','T'];ARMS=['UNICA','F7','J']+POL
def rd(p,**kwargs):return pd.read_csv(p,float_precision='round_trip',**kwargs)
def save(t,name):
    extra=dict(compression={'method':'gzip','mtime':0}) if name.endswith('.gz') else {}
    pd.DataFrame(t).to_csv(D/name,index=False,**extra)
def read(n):return rd(D/(n+'.csv'))
def join(n,ext='.csv'):
    return pd.concat([rd(D/(n+'_'+m+ext)) for m in M],ignore_index=True)
