"""Monthly walk-forward log-growth contribution and a separate cost-aware selection."""
import argparse
from collections import deque
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT/"u103"))
from riaddestra import END, PREFIX, History, Ridge, frame, local_data, rank, simulate, weekly, winners

TARGETS = ("U100","U103","U104","U107")
COST_RULE = "U107_costi"
REFERENCE = "U106_60m"


def growth_target(r):
    k = (len(r)+9)//10
    valid = np.isfinite(r)
    anchor = r[valid].mean()
    assert k>0 and (r[valid]>-1).all()
    return k*np.log1p((r-anchor)/(k*(1+anchor)))


def forecast(m,cache,dest,cut):
    dest.mkdir(parents=True,exist_ok=True)
    hist = History(m,cache,cut)
    state = weekly(hist,m,dest)
    roster = frame(m,cache,cut)
    with np.load(cache/(m+".npz")) as f:
        opening = f["open"][:len(hist.dates)]
    exchange = pd.read_csv(PROJECT/f"u106/risultati/scambi_{m}.csv",parse_dates=["origine"])
    swaps = {d:g for d,g in exchange[exchange.modello.eq(REFERENCE)].groupby("origine")}
    engines = {model:Ridge(5) for model in TARGETS}
    todo = deque()
    prior_ids = np.array([],dtype=int)
    prior_date = None
    orders, months, snapshots = [],[],[]
    for day,g in roster.groupby("date",sort=True):
        while todo and todo[0][0]<day:
            _,old,r = todo.popleft()
            if np.isfinite(r).sum()<8:
                continue
            ordinal = rank(r)
            ordinal[~np.isfinite(r)] = np.nan
            top = winners(r)
            goals = (ordinal,top,top-winners(-r),growth_target(r))
            for model,y in zip(TARGETS,goals):
                engines[model].add(old,y,np.ones(len(r)))
        t = hist.dates.get_loc(day)-1
        ids = hist.tickers.get_indexer(g.ticker)
        assert ids.min()>=0 and (g.known==hist.dates[t]).all() and hist.dates[t]<day and g.family.is_unique
        features,mom,_ = local_data(hist,t,ids,state[day][ids])
        x = features["neutra"]
        if day.year>=2020:
            names = g.ticker.to_numpy()
            fallback = np.mean(np.column_stack([rank(v) for v in mom.T]),axis=1)
            scores = {model:engine.predict(x,fallback) for model,engine in engines.items()}
            nfit = engines["U107"].n
            score = scores["U107"].copy()
            if prior_date is not None and nfit>=12:
                observed = np.isfinite(opening[prior_date,prior_ids]) & (opening[prior_date,prior_ids]>0)
                score += .003*np.isin(ids,prior_ids[observed])
            scores[COST_RULE] = score
            k = (len(names)+9)//10
            picks = {model:np.lexsort((names,-s))[:k] for model,s in scores.items()}
            expected = set(names[picks["U103"]])
            if day in swaps:
                change = swaps[day]
                leaving,entering = set(change.esce),set(change.entra)
                assert leaving<=expected and not (entering&expected) and len(entering)==len(leaving)
                expected = expected.difference(leaving).union(entering)
            picks[REFERENCE] = np.flatnonzero(np.isin(names,list(expected)))
            end = g.end.iloc[0]
            r = g.ret.to_numpy()
            hi,lo = winners(r),winners(-r)
            for model,sels in picks.items():
                assert len(np.unique(sels))==k
                orders.append(pd.DataFrame(dict(origine=day,ticker=names[sels],modello=model,scelta="decile",peso=1/k)))
                if pd.notna(end):
                    months.append(dict(origine=day,fine=end,modello=model,k=k,mesi_fit=nfit,
                                       quota=np.nansum(hi[sels])/np.nansum(hi),bottom=np.nansum(lo[sels])/np.nansum(lo)))
            prior_ids = ids[picks[COST_RULE]]
            prior_date = t+1
            snapshots.append(pd.DataFrame(dict(origine=day,ticker=names,**scores,mesi_fit=nfit)))
        if pd.notna(g.end.iloc[0]):
            todo.append((g.end.iloc[0],x,g.ret.to_numpy()))
    return hist,opening,pd.concat(orders,ignore_index=True),pd.DataFrame(months),pd.concat(snapshots,ignore_index=True)


def run(m,cache,work,out):
    dest = work/m
    hist,opening,orders,months,scores = forecast(m,cache,dest,END)
    orders.to_csv(dest/"scelte.csv.gz",index=False,float_format="%.15g")
    simulate(hist,opening,m,dest)
    op = pd.read_csv(dest/"aperture.csv.gz",parse_dates=["data"]).rename(columns={"data":"origine"})
    op["netto"] = op.groupby("modello").apertura.shift(-1)/op.apertura-1
    months = months.merge(op[["origine","modello","netto"]],on=["origine","modello"],validate="one_to_one")
    assert len(months)==82*6 and months.netto.notna().all()
    keys = ["origine","fine","modello"]
    ref104 = pd.read_csv(PROJECT/f"u104/risultati/mesi_{m}.csv",parse_dates=keys[:2])
    ref106 = pd.read_csv(PROJECT/f"u106/risultati/mesi_{m}.csv",parse_dates=keys[:2])
    old = pd.concat([ref104,ref106[ref106.modello.eq(REFERENCE)]]).sort_values(keys)
    new = months[months.modello.isin(old.modello.unique())].sort_values(keys)
    np.testing.assert_array_equal(old[keys].values,new[keys].values)
    np.testing.assert_allclose(new[["netto","quota"]],old[["netto","quota"]],rtol=3e-11,atol=2e-12)
    sub = dest/"taglio"
    sub.mkdir(exist_ok=True)
    with np.load(cache/(m+".npz")) as f:
        keep = pd.DatetimeIndex(f["dates"])<=PREFIX
        np.savez_compressed(sub/(m+".npz"),**{col:f[col] if col=="names" else f[col][keep] for col in f.files})
    _,_,short_orders,_,short = forecast(m,sub,dest/"prefisso",PREFIX)
    pd.testing.assert_frame_equal(scores[scores.origine<=PREFIX].reset_index(drop=True),short,check_exact=True)
    pd.testing.assert_frame_equal(orders[orders.origine<=PREFIX].reset_index(drop=True),short_orders,check_exact=True)
    out.mkdir(exist_ok=True,parents=True)
    months.to_csv(out/f"mesi_{m}.csv",index=False,float_format="%.15g")
    orders[orders.modello.isin(["U107",COST_RULE])].to_csv(out/f"scelte_{m}.csv.gz",index=False,
        float_format="%.15g",compression={"method":"gzip","mtime":0})
    print(m,len(scores),"righe con punteggi,",len(short),"al taglio,",len(old),"rendimenti riconciliati",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("market",choices=["EU","USA","TR"])
    for f in ["cache","work","out"]:
        p.add_argument(f,type=Path)
    a=p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning)
        run(a.market,a.cache,a.work,a.out)
