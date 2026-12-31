from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t as student
from scipy.sparse.csgraph import connected_components
from modello import corr,rank,ratio,sposta
from valuta import boot
P=Path('esiti5');Q=Path('privati5')
for p in (P,Q):p.mkdir(exist_ok=True)
assert __debug__
def save(rows,n):
    pd.DataFrame(rows).to_csv(P/(n+'.csv'),index=False,float_format='%.11g')
def code(s,v):
    # Le parità al bordo hanno rango medio. Nessun input futuro nella classe prevista.
    n=v.sum(1)[:,None];k=n//5;r=rank(s,v)
    return (r<=k)&v,(r>k)&(r<=n-k)&v,(r>n-k)&v
def weights(v):
    return v/v.sum(1).clip(1)[:,None]
def mean(x,v):
    m=v&np.isfinite(x)
    return np.where(m.any(1),(weights(m)*np.where(m,x,0.)).sum(1),np.nan)
def pct(x,v):
    r=rank(x,v);return np.where(v,(r-0.5)/v.sum(1).clip(1)[:,None],0)
def stress(x):
    # Rendimenti totali giornalieri del riferimento. Nessun riempimento delle sedute mancanti.
    a=pd.Series(x);vol=a.rolling(21).std()
    level=vol.shift(1).rolling(252).median()
    ret=np.expm1(np.log1p(a).rolling(504).sum())
    return pd.DataFrame({'ritorno':ret,'vol':vol,'mediana':level,'ribasso':(ret<0).where(ret.notna()).astype(float),
                         'alta':(vol>level).where(level.notna()&vol.notna()).astype(float)})
def clones(r,tt,elig,adv):
    out=np.zeros_like(elig)
    for i,t in enumerate(tt):
        sel=np.flatnonzero(elig[i])
        if not len(sel):continue
        past=r[t-62:t+1][:,sel]
        good=np.isfinite(past).all(0)&(np.ptp(past,axis=0)>0)
        if not good.any():continue
        j=sel[good];x=past[:,good];x-=x.mean(0)
        x/=np.linalg.norm(x,axis=0)
        lab=connected_components(x.T@x>.98,directed=False,return_labels=True)[1]
        ids=np.lexsort((j,-adv[i,j],lab));use=ids[np.r_[True,np.diff(lab[ids])!=0]]
        out[i,j[use]]=True
        assert use.size==np.unique(lab).size
    return out
def loadarea(m):
    from dati import panel
    from diretto import clean
    d=clean(m)
    if m=='TR':return d
    with np.load(panel/f'{m}.npz') as ar:
        idx=pd.DatetimeIndex(ar['dates']);n=idx.searchsorted('2026-11-02',side='right')
        idx=idx[:n];assert idx.is_unique and idx.is_monotonic_increasing and idx[-1]==d['days'][-1]
        np.testing.assert_array_equal(idx[-len(d['days']):],d['days'])
        o,h,l,c,v=[ar[k][:n].astype(float) for k in ['open','high','low','close','volume']]
    valid=(o>0)&(c>0)&(h>=l)&(l>0)&np.isfinite(o+c+h+l)
    bad=valid&((o>h*1.00001)|(o<l*.99999)|(c>h*1.00001)|(c<l*.99999))
    ok=valid&~bad
    d.update(days=idx,o=np.where(ok,o,np.nan),c=np.where(ok,c,np.nan),v=np.where(ok&np.isfinite(v)&(v>0),v,0.),
        bad=bad,div=np.zeros_like(c),mo=np.flatnonzero(~idx.to_period('M').duplicated()))
    return d
def grid(d,k,t,j):
    a=np.full((t.max()+1,j.max()+1),np.nan);a[t,j]=d[k];return a
