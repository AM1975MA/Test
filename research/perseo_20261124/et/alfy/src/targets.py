import numpy as np
from scipy.linalg import eigh
from .data import C

def pca_basis(history):
    """Right singular vectors of centered trailing returns. No future membership."""
    n=C['pca_components']
    a=history-history.mean(axis=0)
    if len(a)!=252 or a.shape[1]<=n or not np.isfinite(a).all():
        raise ValueError('PCA sample')
    dual=a.shape[1]>len(a)
    M=a@a.T if dual else a.T@a
    val,vec=eigh(M,subset_by_index=[len(M)-n,len(M)-1],check_finite=False)
    if val[0]<max(1e-18,val[-1]*1e-12):
        raise ValueError('PCA rank')
    return (a.T@vec)/np.sqrt(val) if dual else vec

def forward(p,t,h,ix):
    """Cash dividends per post-split share, ex-date. Entry ex-date excluded.
    A delisting first observed before exit uses the last available close,
    cash held until horizon. Missing exits without a delisting stay unknown.
    """
    t0=t+1
    end=t0+h
    if end>=len(p['open']):
        return np.full(len(ix),np.nan)
    buy=p['open'][t0,ix]
    span=slice(t0+1,end+1)
    dead=p['status'][span,ix]=='DELISTED'
    active=~np.maximum.accumulate(dead,axis=0)
    qty=np.cumprod(np.where(active,p['split'][span,ix],1),axis=0)
    cash=(qty*np.where(active,p['div'][span,ix],0)).sum(axis=0)
    proceeds=qty[-1]*p['open'][end,ix]
    if dead.any():
        path=p['close'][t0:end,ix]
        valid=np.isfinite(path)&np.vstack([np.ones(len(ix),bool),active[:-1]])
        idx=np.where(valid,np.arange(h)[:,None],-1).max(axis=0)
        proxy=np.take_along_axis(path,np.maximum(idx,0)[None,:],axis=0)[0]
        at_price=np.vstack([np.ones(len(ix)),qty[:-1]])[np.maximum(idx,0),np.arange(len(ix))]
        proceeds=np.where(dead.any(axis=0),proxy*at_price,proceeds)
    return (proceeds+cash)/buy-1

def labels(p,t,h,ix,sigma,B):
    r=forward(p,t,h,ix)
    residual=r-B@(B.T@r) if np.isfinite(r).all() else np.full_like(r,np.nan)
    return np.column_stack((r,r/(sigma*np.sqrt(h)),residual))
