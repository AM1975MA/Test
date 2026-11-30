"""One ETF ranking for all universes; the scorer receives only past returns."""
import argparse
from itertools import pairwise
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "u60"))
from ranking60 import CUTOFF, START, decision_dates, prices, scores


def peer_median(returns):
    factor = np.full_like(returns, np.nan)
    for daily, result in zip(returns, factor):
        idx = np.flatnonzero(np.isfinite(daily))
        n = len(idx)
        if n <= 10:
            continue
        idx = idx[np.argsort(daily[idx], kind="stable")]
        a, b = (n-2)//2, (n-1)//2
        rank = np.arange(n)
        result[idx] = (daily[idx[a + (rank <= a)]] + daily[idx[b + (rank <= b)]]) / 2
    return factor


def estimate(returns, factor, fresh):
    if returns.shape[0] != 189 or returns.shape != factor.shape:
        raise ValueError("Expected 126 estimation and 63 formation returns")
    valid = np.isfinite(returns) & np.isfinite(factor)
    y = np.where(valid, returns, 0.)
    x = np.where(valid, factor, 0.)
    history, recent = slice(None,126), slice(126,None)
    nh, nr = valid[history].sum(axis=0), valid[recent].sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        yc = np.where(valid[history], y[history] - y[history].sum(axis=0)/nh, 0.)
        xc = np.where(valid[history], x[history] - x[history].sum(axis=0)/nh, 0.)
        xx = (xc**2).sum(axis=0)
        beta = (xc*yc).sum(axis=0) / xx
        total_vol = np.sqrt((yc**2).sum(axis=0)/(nh-1))
        spec_vol = np.sqrt(((yc-xc*beta)**2).sum(axis=0)/(nh-1))
    legal = (fresh & (nh>=100) & (nr>=57) & (np.count_nonzero(y[history],axis=0)>=40)
             & (np.count_nonzero(y[recent],axis=0)>=20) & (xx>0) & (total_vol>0) & np.isfinite(spec_vol))
    raw, residual = np.full_like(beta, np.nan), np.full_like(beta, np.nan)
    if legal.any():
        floor = .10*np.median(total_vol[legal])
        scale = np.sqrt(63)/nr[legal]
        strength = y[recent][:,legal].sum(axis=0)
        common = x[recent][:,legal].sum(axis=0)*beta[legal]
        raw[legal] = strength*scale / np.maximum(total_vol[legal],floor)
        residual[legal] = (strength-common)*scale / np.maximum(spec_vol[legal],floor)
    else:
        floor = np.nan
    return residual, raw, beta, spec_vol, floor


def ordered(s, names, limit, mask=None):
    valid = np.isfinite(s)
    if mask is not None:
        valid &= mask
    idx = np.flatnonzero(valid)
    return idx[np.lexsort((names[idx], -s[idx]))][:limit]


def ic(a,b,valid):
    good = valid & np.isfinite(b) & np.isfinite(a)
    if good.sum()<3 or np.unique(a[good]).size<2 or np.unique(b[good]).size<2:
        return np.nan
    return float(np.corrcoef(rankdata(a[good]), rankdata(b[good]))[0,1])


def pair_value(indices, realized):
    if len(indices) != 2:
        return (np.nan,)*3
    a,b = realized[indices]
    pair = np.logaddexp(a,b)-np.log(2) if np.isfinite([a,b]).all() else np.nan
    return a,b,pair


def read_slots(market):
    f = pd.read_csv(HERE.parent / "u60/results" / f"SLOT_{market}.csv.gz", parse_dates=["date"])
    return f.query("bps==15").pivot(index="date",columns="role",values="old").dropna()


def run(market, inputs, tr_cache, out):
    dates,names,op,close = prices(market, inputs, tr_cache)
    names = np.asarray(names, dtype=str)
    ids = pd.Index(names)
    ret = np.diff(np.log(close), axis=0, prepend=np.full((1,len(names)),np.nan))
    factor = peer_median(ret)
    marks = decision_dates(market,dates)
    signals = {d:g for d,g in scores(market,inputs).groupby("signal_date")}
    stamps = pd.DatetimeIndex(sorted(signals))
    slots = read_slots(market)
    months, picks, ranks = [],[],[]
    for k,end in pairwise(marks):
        date = dates[k]
        if date < START or date >= pd.Timestamp("2026-11-01"):
            continue
        past = slice(k-189,k)
        assert past.start>=1 and dates[k-190]<dates[k-64]<dates[k-1]<date
        resid, total, beta, vol, floor = estimate(ret[past],factor[past],np.isfinite(close[k-1]))
        j = stamps.searchsorted(date)-1
        assert j>=0 and pd.Timedelta(0)<date-stamps[j]<=pd.Timedelta(days=7)
        signal = signals[stamps[j]].set_index("ticker").score.reindex(names).to_numpy()
        eligible = np.isfinite(resid)
        native = ordered(signal, names, 10)
        assert len(native)==10
        shortlist = np.zeros(len(names),dtype=bool)
        shortlist[native] = True
        chosen = {"U61":ordered(resid,names,2), "MOM_TOTALE":ordered(total,names,2),
                  "NATIVO":native[:2], "U61_IN_TOP10":ordered(resid,names,2,shortlist)}
        if date in slots.index:
            chosen["U44_TITOLARI"] = ids.get_indexer(slots.loc[date,["A","B"]].tolist())
            assert (chosen["U44_TITOLARI"]>=0).all()
        else:
            chosen["U44_TITOLARI"] = np.array([],dtype=int)
        head = chosen["U61"]
        tied = bool(len(head)==2 and np.sum(np.isclose(resid,resid[head[-1]],atol=0,rtol=0))>1)
        meta = dict(market=market, date=date, month=str(date.to_period("M")), end=dates[end],
                    period="STORIA" if date<CUTOFF else "ESTENSIONE", cutoff=dates[k-1],
                    beta_end=dates[k-64], native_cutoff=stamps[j], eligible=int(eligible.sum()),
                    vol_floor=floor, boundary_tie=tied)
        ranks.append((date,resid,total))
        for label, pair in chosen.items():
            for role,idx in zip(("A","B"),pair):
                picks.append(dict(meta, method=label, role=role, ticker=names[idx], beta=beta[idx],
                                  specific_vol=vol[idx], score=resid[idx], total_score=total[idx], native=signal[idx]))
        # Join outcomes only after all policies have chosen their tickers.
        for lag in (0,1):
            realized = np.log(op[end+lag]/op[k+lag])
            common = eligible & np.isfinite(signal)
            record = dict(meta,lag=lag,entry=dates[k+lag],exit=dates[end+lag],
                          measured=int((eligible&np.isfinite(realized)).sum()), ic=ic(resid,realized,eligible),
                          ic_common=ic(resid,realized,common),ic_native=ic(signal,realized,common),
                          ic_total=ic(total,realized,eligible))
            for label, pair in chosen.items():
                record.update(zip((f"{label}_A",f"{label}_B",f"{label}_PAIR"),pair_value(pair,realized)))
            months.append(record)
    year_ids=sorted(set(d.year for d,_,_ in ranks))
    for year in year_ids:
        sub=[row for row in ranks if row[0].year==year]
        np.savez_compressed(out/f"SCORE_{market}_{year}.npz", names=names,
                            dates=np.array([d.to_datetime64() for d,_,_ in sub]),
                            residual=np.stack([r for _,r,_ in sub]),total=np.stack([t for _,_,t in sub]))
    return months,picks


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--inputs",type=Path,required=True)
    cli.add_argument("--tr-cache",type=Path,default=Path("cache_tr"))
    cli.add_argument("--out",type=Path,required=True)
    opt=cli.parse_args()
    opt.out.mkdir(exist_ok=True,parents=True)
    months,picks=[],[]
    for market in ("USA","EU","TR"):
        m,p=run(market,opt.inputs,opt.tr_cache,opt.out)
        months.extend(m)
        picks.extend(p)
    pd.DataFrame(months).to_csv(opt.out/"MESI.csv",index=False)
    pd.DataFrame(picks).to_csv(opt.out/"SCELTE.csv.gz",index=False,compression={"method":"gzip","mtime":0})
