"""Causal market factors and cross-sectional features, independent of instrument IDs."""

from dataclasses import dataclass
from hashlib import sha256

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist


@dataclass(frozen=True)
class Prices:
    dates: pd.DatetimeIndex
    names: np.ndarray
    open: np.ndarray
    close: np.ndarray


@dataclass(frozen=True)
class Frame:
    day: int
    asset: np.ndarray
    cluster: np.ndarray
    x: np.ndarray
    trend: np.ndarray
    vol21: np.ndarray
    drawdown: np.ndarray


@dataclass(frozen=True)
class Universe:
    equal_open: np.ndarray
    equal_close: np.ndarray
    broad_open: np.ndarray
    broad_close: np.ndarray
    frames: list
    clusters: dict
    audit: list
    defense: np.ndarray
    shock: np.ndarray
    recovery: np.ndarray


def monthly(dates):
    m = dates.to_period("M")
    return np.flatnonzero(np.r_[True,m[1:]!=m[:-1]])


def cluster_sample(returns,fresh):
    n = np.isfinite(returns).sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        ave = np.nansum(returns,axis=0)/n
        centered = returns-ave
        vol = np.sqrt(np.nansum(centered**2,axis=0)/np.maximum(n-1,1))
    ids = np.flatnonzero((n>=100)&(vol>1e-6)&fresh)
    if len(ids)<8:
        return ids,np.arange(len(ids)),vol[ids]
    # Sort by a signature of the known return history before deterministic linkage.
    # Hence a ticker rename or column permutation cannot break correlation ties.
    signatures = [sha256(np.nan_to_num(returns[:,j],nan=1e9).tobytes()).digest() for j in ids]
    order = sorted(range(len(ids)),key=signatures.__getitem__)
    ids = ids[order]
    z = np.nan_to_num(centered[:,ids],nan=0.)
    norm = np.linalg.norm(z,axis=0)
    dist = pdist((z/norm).T,metric="sqeuclidean")/2.
    labels = fcluster(linkage(dist,method="complete"),.20,criterion="distance")-1
    return ids,labels,vol[ids]


def weights(labels,vol):
    v = 1/np.sqrt(vol)
    mid = np.median(v)
    v = np.clip(v,.5*mid,2*mid)
    return v/(np.bincount(labels,weights=v)[labels]*(1+labels.max()))


def index_step(level,price,previous,idx,w):
    buy = price[idx]
    ref = previous[idx]
    valid = np.isfinite(buy)&np.isfinite(ref)
    move = np.divide(buy,ref,out=np.ones_like(ref),where=valid)-1.
    return level*(1.+w@move)


def pct_level(c,n):
    return c/c.shift(n)-1.


def aligned(a,day):
    return a.iloc[day].to_numpy()


def prepare(price):
    d,n = price.close.shape
    marks = monthly(price.dates)
    events = set(marks)
    with np.errstate(invalid="ignore",divide="ignore"):
        ret = np.diff(np.log(price.close),axis=0,prepend=np.full((1,n),np.nan))
    asof_close = pd.DataFrame(price.close).ffill(limit=2)
    marks_close = asof_close.to_numpy()
    eq = np.ones((d,2))
    broad = np.ones((d,2))
    idx = np.array([],dtype=int)
    group = idx
    uniform = balanced = np.array([])
    coverage = []
    memberships = {}
    for k in range(1,d):
        if k in events:
            idx,group,vol = cluster_sample(ret[max(0,k-126):k],np.isfinite(marks_close[k-1]))
            if len(idx)<8:
                idx,group = np.array([],dtype=int),np.array([],dtype=int)
            else:
                balanced = weights(group,vol)
                uniform = np.full(len(idx),1./len(idx))
                assert np.isclose(balanced.sum(),1.)
            memberships[k] = idx.copy(),group.copy()
            if len(idx):
                coverage.append(dict(index=k,date=price.dates[k],last_close=price.dates[k-1],
                    instruments=len(idx),clusters=1+int(group.max()),effective_etfs=1./(balanced@balanced),
                    effective_clusters_equal=1./np.square(np.bincount(group,weights=uniform)).sum(),
                    max_cluster_equal=np.bincount(group,weights=uniform).max(),
                    max_cluster_broad=np.bincount(group,weights=balanced).max()))
        if len(idx)==0:
            eq[k] = eq[k-1,-1]
            broad[k] = broad[k-1,-1]
            continue
        for col,p in enumerate((price.open,price.close)):
            eq[k,col] = index_step(eq[k-1,-1],p[k],marks_close[k-1],idx,uniform)
            broad[k,col] = index_step(broad[k-1,-1],p[k],marks_close[k-1],idx,balanced)

    # All feature rows use a close no later than the previous session.
    close = asof_close.shift(1)
    close_log = np.log(close)
    past_ret = pd.DataFrame(ret).shift(1)
    eq_hist = pd.Series(np.log(eq[:,1])).shift(1)
    broad_hist = pd.Series(np.log(broad[:,1])).shift(1)
    vol = past_ret.rolling(21,min_periods=16).std()
    vol63 = past_ret.rolling(63,min_periods=50).std()
    vola = (vol*np.sqrt(21)).clip(lower=.008)
    vola63 = (vol63*np.sqrt(63)).clip(lower=.014)
    r5,r21,r63 = (close_log.diff(k) for k in (5,21,63))
    draw = close/close.rolling(21,min_periods=16).max()-1.
    draw63 = close/close.rolling(63,min_periods=50).max()-1.
    rev5 = close/close.rolling(5,min_periods=4).min()-1.
    low_fraction = past_ret.lt(0).astype(float).where(past_ret.notna()).rolling(21,min_periods=16).mean()
    mkt_ret = broad_hist.diff()
    mkt_vol = mkt_ret.rolling(21,min_periods=16).std()
    mkt_dd = pct_level(np.exp(broad_hist),21)
    corr = past_ret.rolling(63,min_periods=50).corr(mkt_ret)
    breadth = np.zeros(d)
    idx = np.array([],dtype=int)
    momentum = r21.to_numpy()
    for k in range(d):
        if k in memberships:
            idx,grp = memberships[k]
            if len(idx):
                w = weights(grp,np.nanstd(ret[max(0,k-126):k,idx],axis=0,ddof=1))
        valid = np.isfinite(momentum[k,idx])
        breadth[k] = np.average(momentum[k,idx][valid]>0,weights=w[valid]) if valid.any() else .5
    defense = ((mkt_dd<(-mkt_vol*np.sqrt(21)))&(breadth<.40)).to_numpy()
    shock = (draw < -3*vol.clip(.02,.06)).to_numpy()
    recovery = ((r5>0)&(rev5>vol)).to_numpy()
    features = []
    for k,(idx,group) in memberships.items():
        if not len(idx):
            continue
        def value(v):
            return aligned(v,k)[idx]

        a5,a21,a63 = value(r5),value(r21),value(r63)
        sv,lv = value(vola),value(vola63)
        rel21 = a21-broad_hist.diff(21).iat[k]
        rel63 = a63-broad_hist.diff(63).iat[k]
        side = np.column_stack([.35*a21/sv+.65*a63/lv,
            .35*(a21-eq_hist.diff(21).iat[k])/sv+.65*(a63-eq_hist.diff(63).iat[k])/lv,
            .35*rel21/sv+.65*rel63/lv])
        valid = np.isfinite(side).all(axis=1)&np.isfinite(a5)
        if valid.sum()<8:
            continue
        denom = value(vol63)
        vol_ratio = np.divide(value(vol),denom,out=np.zeros_like(denom),where=denom>1e-8)
        x = np.column_stack([a5/sv,a21/sv,a63/lv,rel21/sv,rel63/lv,
                  value(draw)/sv,value(draw63)/lv,value(rev5)/sv,np.log(sv/.04),
                  vol_ratio,value(corr),value(low_fraction)-.5,
                  np.full(len(idx),mkt_dd.iat[k]),np.full(len(idx),breadth[k]-.5)])
        x = np.clip(np.nan_to_num(x,nan=0.,posinf=0.,neginf=0.),-8,8)
        features.append(Frame(k,idx[valid],group[valid],x[valid],side[valid],sv[valid],value(draw)[valid]))
    return Universe(eq[:,0],eq[:,1],broad[:,0],broad[:,1],features,memberships,coverage,defense,shock,recovery)
