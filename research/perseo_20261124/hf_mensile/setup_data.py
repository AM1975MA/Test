import os,sys,hashlib
from pathlib import Path
import pandas as pd,numpy as np
Q=Path(os.environ['PERSEO_Q']).resolve()
ARC=Path(os.environ['PERSEO_ARC']).resolve()
W=Path(os.environ['PERSEO_WEIGHTS']).resolve()
P=Q/'inputs/Perseo_F29/frozen'
S=Q/'studio/risultati'
T=Q/'sviluppo/risultati'
L=ARC/'studio/risultati'
K=['market','date']
H=K+['ticker']
M=['USA','EU','TR']
D=pd.Timestamp('2026-11-02')
B=pd.Timestamp('2022-01-01')
sys.path[:0]=[str(Q/'sviluppo'),str(Q/'studio'),str(Q/'strategia'),str(ARC/'studio')]
def select_panel():
 z=pd.read_csv(T/'t00_rosa.csv',usecols=H+['position','incumbent','in10','plan_known','rank_known','archive_fallback'],parse_dates=['date','plan_known','rank_known'])
 z=z[z.date.lt(D)].sort_values(H).reset_index(drop=True)
 assert not z.duplicated(H).any() and z.groupby(K).in10.sum().eq(10).all()
 assert (z.plan_known<z.date).all() and (z.rank_known.isna()|z.rank_known.lt(z.date)).all()
 assert z.groupby('market').date.nunique().eq(82).all()
 return z
def inputs(z,cut=None):
 x=np.full((len(z),256),np.nan,dtype='f')
 past=[]
 for m,g in z.groupby('market'):
  with np.load(P/'corrette'/f'{m}.npz') as raw:
   dates=pd.DatetimeIndex(raw['dates'])
   names=pd.Index(raw['names']); close=raw['close']
   if cut is not None:
    past_mask=dates<cut
    close=close[past_mask]; dates=dates[past_mask]
   for row in g.itertuples():
    k=dates.searchsorted(row.date)
    col=names.get_loc(row.ticker)
    s=close[:k,col]; idx=np.flatnonzero(np.isfinite(s)&(s>0))[-256:]
    assert len(idx)>0 and dates[idx[-1]]<row.date
    x[row.Index,-len(idx):]=s[idx]/s[idx[-1]]
    past.append((row.Index,dates[idx[-1]],len(idx),hashlib.sha256(x[row.Index].tobytes()).hexdigest()))
 audit=pd.DataFrame(past,columns=['i','last','n','sha256']).set_index('i').sort_index()
 assert np.all(x[:,-1]==1) and (audit['last']<z.date).all()
 return x,audit
if __name__=='__main__':
 z=select_panel(); x,audit=inputs(z)
 np.save('tmp/x.npy',x)
 z.join(audit).to_csv('tmp/universe.csv',index=False)
 print(z.groupby('market').size(),audit.n.describe())
