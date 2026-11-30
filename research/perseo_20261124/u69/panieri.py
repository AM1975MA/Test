"""Calendari, prezzi e famiglie dei tre mercati. Eseguire dalla directory di replay U62."""
from dataclasses import dataclass
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
for directory in ("u46", "u60", "u64", "u67"):
    sys.path.insert(0, str(PROJECT / directory))
from universe import cluster_sample
from ranking60 import prices, scores
from ranking_tr import signals
from veto import scegli_coppia

@dataclass
class Roster:
    entry: int
    end: int
    reps: np.ndarray
    groups: np.ndarray
    native: np.ndarray
    score_date: pd.Timestamp

@dataclass
class Market:
    label: str
    dates: pd.DatetimeIndex
    names: np.ndarray
    families: np.ndarray
    close: np.ndarray
    execution: np.ndarray
    months: list

def ranks(values):
    result = np.full(len(values), np.nan)
    valid = np.isfinite(values)
    if valid.any():
        result[valid] = (rankdata(values[valid]) - .5) / valid.sum()
    return result

def clusters(close, k, reps):
    ids = np.flatnonzero(reps >= 0)
    group = np.full(len(reps), -1, dtype=int)
    window = close[k-126:k+1, reps[ids]]
    ii, g, _ = cluster_sample(np.diff(np.log(window), axis=0), np.isfinite(window[-3:]).any(axis=0))
    if len(ii) >= 8:
        group[ids[ii]] = g
    return group

def empirical_twins(returns):
    """Pairwise complete observations for correlation and tracking error."""
    obs = np.isfinite(returns).astype(float)
    v = np.nan_to_num(returns)
    n = obs.T @ obs
    denominator = np.maximum(1, n)
    sums = v.T @ obs
    ss = (v*v).T @ obs - sums**2 / denominator
    cov = v.T @ v - sums*sums.T / denominator
    corr = cov / np.sqrt(np.maximum(ss*ss.T, 1e-30))
    te = np.sqrt(np.maximum(ss+ss.T-2*cov, 0) * 252 / np.maximum(n-1, 1))
    return (n>=110) & (corr>=.997) & (te<=.015)

def input_window(close,k,columns,previous_allowed):
    history=close[k-128:k+1,columns].copy()
    if previous_allowed:
        # Some exchanges are closed on a day present in the shared basket calendar.
        for offset in (-2,-3):
            missing=~np.isfinite(history[-1])
            history[-1,missing]=history[offset,missing]
    return history

def standard_market(market, inputs):
    dates, names, execution, close = prices(market, inputs, Path("cache_tr"))
    native = scores(market, inputs).pivot(index="signal_date", columns="ticker", values="score").reindex(columns=names)
    catalog = pd.read_csv(HERE/"FAMIGLIE.csv").query("market==@market").set_index("ticker").loc[names]
    families, codes = np.unique(catalog.family, return_inverse=True)
    first = np.where(np.isfinite(close).any(axis=0), np.isfinite(close).argmax(axis=0), len(close))
    priority = np.lexsort((names, first))
    calendar = pd.read_csv(PROJECT/"u60/results/COPERTURA.csv").query("market==@market")
    by_month = dict(zip(pd.to_datetime(calendar.date).dt.to_period("M"), pd.to_datetime(calendar.date), strict=True))
    starts = dates[np.r_[True, dates.to_period("M")[1:] != dates.to_period("M")[:-1]]]
    marks = [dates.get_loc(by_month.get(s.to_period("M"), s)) for s in starts]
    months = []
    for i, j in zip(marks, marks[1:]):
        if i < 130 or j+1>=len(dates):
            continue
        _, ok = signals(input_window(close,i-1,slice(None),True),128)
        order = priority[ok[priority]]
        _, ix = np.unique(codes[order], return_index=True)
        cand = order[np.sort(ix)]
        similar = empirical_twins(np.diff(np.log(close[i-127:i,cand]), axis=0))
        keep = []
        for f in range(len(cand)):
            if not similar[f, keep].any():
                keep.append(f)
        reps = np.full(len(families), -1, dtype=int)
        reps[codes[cand[keep]]] = cand[keep]
        g = clusters(close, i-1, reps)
        s = np.full(len(families), np.nan)
        slot = native.index.searchsorted(dates[i])-1
        stamp = native.index[slot] if slot>=0 else pd.NaT
        if slot>=0 and (dates[i]-stamp).days<=7:
            s[reps>=0] = native.iloc[slot].to_numpy()[reps[reps>=0]]
        months.append(Roster(i, j, reps, g, s, stamp))
    return Market(market, dates, names, families, close, execution, months)

def trade_republic(price_file):
    with np.load(price_file) as book:
        dates = pd.DatetimeIndex(book["dates"])
        names, close = book["names"], book["close"]
    with np.load(PROJECT/"u64/results/PANNELLO_MENSILE.npz") as src:
        p = dict(src)
    with np.load(PROJECT/"u67/results/CLUSTER.npz") as src:
        groups = dict(zip(src["dates"], src["labels"], strict=True))
    fits = pd.read_csv(PROJECT/"u66/results/FIT_CURVA.csv", float_precision="round_trip").query("modello=='BASE'").set_index("data")
    np.testing.assert_array_equal(names, p["isin"])
    months = []
    for t, date in enumerate(pd.DatetimeIndex(p["dates"])):
        key = str(date.date())
        i, j = dates.get_indexer([date, p["end"][t]])
        assert dates[i-1] == pd.Timestamp(p["known"][t])
        rep = p["representative"][t]
        g = groups[key] if key in groups else clusters(close, i-1, rep)
        s = np.full(len(rep), np.nan)
        if key in fits.index:
            w = fits.loc[key, [f"w{x}" for x in range(5)]].to_numpy(dtype=float)
            s = p["x"][t,:,:5].astype(float) @ w
        months.append(Roster(i, j, rep, g, s, dates[i-1]))
    return Market("TR", dates, names, p["families"], close, close, months)

def group_peers(values, groups):
    """Leave-one-out mean, with basket excluding the ETF for singletons."""
    if len(values)<2:
        return values.copy()
    unique, codes = np.unique(groups, return_inverse=True)
    sums = np.bincount(codes, weights=values, minlength=len(unique))
    counts = np.bincount(codes, minlength=len(unique))
    fallback = (values.sum()-values)/(len(values)-1)
    return np.where((counts[codes]>1)&(groups>=0), (sums[codes]-values)/np.maximum(counts[codes]-1,1), fallback)

def snapshot(m, month, k):
    ids = np.flatnonzero(month.reps>=0)
    # Prices after the signal are never passed to the feature constructor.
    history = input_window(m.close,k,month.reps[ids],m.label!="TR")
    raw, eligible = signals(history,128)
    raw, ids = raw[eligible], ids[eligible]
    if len(ids)<8:
        return ids, None, None
    d = np.diff(np.log(history[-64:,eligible]), axis=0)
    short_vol = np.nanstd(d[-21:],axis=0,ddof=1)
    vol_ratio = np.nanmedian(short_vol / np.maximum(raw[:,3],1.e-10))
    state = np.array([(raw[:,0]>0).mean(), (raw[:,1]>0).mean(), np.clip(vol_ratio,.1,3.)])
    group = month.groups[ids]
    peer21, peer63, peerv = [group_peers(raw[:,f],group) for f in (0,1,3)]
    inputs = np.column_stack((raw[:,:5], peer21, peer63, raw[:,0]-peer21, raw[:,1]-peer63, raw[:,3]-peerv))
    local = np.column_stack([ranks(v)-.5 for v in inputs.T])
    x = np.column_stack([local, local*(state[1]-.5), local*(state[2]-1.)])
    return ids, state, x
