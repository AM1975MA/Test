"""Common I/O. ET64 files are immutable inputs."""
import os,sys,gzip
from pathlib import Path
import numpy as np,pandas as pd
H=Path(__file__).resolve().parent
P=H.parent
sys.path.insert(0,str(P/'et64'))
from shared import M,blocks
from estimate import REL,fit
O=H/'out';T=H/'tables'
for folder in [O,T]:folder.mkdir(exist_ok=True)
SEED=671216
MODELS=['NETTO','MESE','ORIZZONTE','PIANO']
def save(v,k):
    pd.DataFrame(v).to_csv(O/(k+'.csv'),index=False,float_format='%.17g')
def get(k):
    return pd.read_csv(O/(k+'.csv'),float_precision='round_trip')
def prior(k):
    return pd.read_csv(P/'et64/out'/(k+'.csv'),float_precision='round_trip')
def pack(v,k):
    b=gzip.compress(v.to_csv(index=False,float_format='%.15g').encode(),compresslevel=6,mtime=0)
    if len(b)>570000:
        j=len(v)//2
        pack(v.iloc[:j],k+'_a');pack(v.iloc[j:],k+'_b')
    else:(T/(k+'.csv.gz')).write_bytes(b)
def packed(prefix,folder=T):
    return pd.concat([pd.read_csv(x) for x in sorted(folder.glob(prefix+'*.csv.gz'))],ignore_index=True)
def score(v):
    return .5+.5*np.where(np.abs(v)<=1e-9,0,np.sign(v))
def old_book(m):
    return packed('nav_'+m,P/'et64/tables')
def periods(m,c):
    a=prior('application').query('market==@m').sort_values('mi')
    assert list(a.start)==list(c.bound[:-1]) and list(a.end_index)==list(c.bound[1:])
    # Run a day at a time without querying the future event at formation.
    mask=np.zeros(c.n,dtype=bool)
    for i in range(c.bound[0],c.n-1):
        if i==c.bound[c.mi[i]]:
            initial=c.ids[i].copy()
            active=True
        if not np.array_equal(initial,c.ids[i]):active=False
        mask[i]=active
    for v in a.itertuples():
        assert mask[v.start:v.stop].all() and not mask[v.stop:v.end_index].any() and v.start<v.stop
        assert v.date==str(c.days[v.start].date())
        if v.reset:assert str(c.days[v.stop].date())==v.reset_date
    return mask,a
