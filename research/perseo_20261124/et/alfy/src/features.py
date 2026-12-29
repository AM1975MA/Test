import numpy as np
import pandas as pd
from scipy.stats import rankdata
from .data import prev

def roll(a,n,op='mean'):
    return getattr(pd.DataFrame(a).rolling(n,min_periods=n),op)().to_numpy()

def features(p):
    r=p['ret']
    log=np.log1p(r)
    x={}
    for n in (1,2,3,4,5,21,63,126,252):
        m=np.expm1(roll(log,n,'sum'))
        if n>=5:
            x[f'mom{n}']=m
        if n<=5:
            x[f'rev{n}']=-m
    for n in (5,21,63):
        x[f'sd{n}']=roll(r,n,'std')
    x['skew21']=roll(r,21,'skew')
    nav=np.nancumsum(log,axis=0)
    x['high252']=np.where(np.isfinite(x['mom252']),np.expm1(nav-roll(nav,252,'max')),np.nan)
    # Volume and prior volume in identical units after splits.
    units=np.cumprod(p['split'],axis=0)
    v=p['volume']/units
    with np.errstate(divide='ignore',invalid='ignore'):
        x['vrel21']=v/roll(v,21)
    return x

def transforms(X,g):
    """Univariate ranks and z-scores, inside a single causal cross section."""
    def both(a):
        sd=a.std(axis=0)
        return np.hstack(((rankdata(a,axis=0)-.5)/len(a)-.5,
                          (a-a.mean(axis=0))/np.where(sd>1e-14,sd,1.)))
    y=both(X)
    within=np.zeros_like(y)
    for group in np.unique(g):
        ix=g==group
        if group and ix.sum()>1:
            within[ix]=both(X[ix])
    return np.hstack([y,within])
