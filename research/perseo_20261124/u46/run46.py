"""Run the common 2020–2026 ablations, stress cases and causal audit."""

from collections import defaultdict
from dataclasses import replace
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from forecast import build, grade
from portfolio import RULES, execute, plans, select
from universe import Prices, prepare


ROOT = Path("review_src").resolve()
OUT = Path(__file__).resolve().parent/"results"
STUDY = pd.Timestamp("2020-01-02")
END = pd.Timestamp("2026-07-01")
GEO = ("USA","EU","TR")
CASES = ((15,0),(30,0),(15,1))
sys.path.insert(0,str(ROOT/"checkpoint"/"research"/"perseo_20261124"/"u24"))
from broker_cost import solve_budget


def load_prices(market):
    raw = ROOT/"u19_raw"
    catalogue_n = {"USA":149,"EU":165,"TR":1846}[market]
    if market=="TR":
        source = raw/"data"/"TR1846_OHLCV.npz"
        day_open,day_close,names_column = "open_observed","observed","names"
    else:
        source = next((raw/"sources").rglob(f"{market}{catalogue_n}_ORIGINAL_STATE.npz"))
        day_open,day_close,names_column = "observed","observed","tickers"
    with np.load(source,allow_pickle=False) as z:
        dates = pd.DatetimeIndex(z["dates"])
        # The EU archive schema appends two synthetic cash positions to its 165 instruments.
        columns = slice(None,catalogue_n)
        names = z[names_column][columns]
        assert len(names)==len(np.unique(names))==catalogue_n
        op,cl = z["O"][:,columns].copy(),z["C"][:,columns].copy()
        for bar,mask in ((op,day_open),(cl,day_close)):
            if mask in z.files:
                bar[~z[mask][:,columns]] = np.nan
            assert (bar[np.isfinite(bar)]>0.).all()
    if market=="TR":
        catalog = pd.read_csv(raw/"data"/"TR1846_CLASSIFICATION.csv")
        assert set(names)==set(catalog.loc[catalog.tradable,"isin"])
    assert dates.is_monotonic_increasing and dates.is_unique and dates[-1]==END and STUDY in dates
    return Prices(dates,names,op,cl),source


def statistics(day,nav):
    assert len(day)==len(nav) and (nav>0).all()
    years = (day[-1]-day[0]).days/365.2425
    ret = nav[-1]/nav[0]-1
    return dict(begin=day[0],end=day[-1],cagr=(1+ret)**(1/years)-1,
                maxdd=(nav/np.maximum.accumulate(nav)-1).min(),ret=ret)


def by_period(dates,nav):
    cut = dates.searchsorted("2023-01-01")
    ends = np.r_[0,np.flatnonzero(dates.year[1:]!=dates.year[:-1])+1,len(dates)-1]
    sleeves = [("INTERO",0,len(nav)-1),("2020–2022",0,cut),("2023–2026",cut,len(nav)-1)]
    sleeves += [(str(dates[i].year),i,j) for i,j in zip(ends[:-1],ends[1:]) if j>i]
    return [dict(period=label,**statistics(dates[i:j+1],nav[i:j+1])) for label,i,j in sleeves]


def causal_audit(market,prices,universe,predictions):
    # A prefix ending at the decision open removes every future label. Change
    # that open and close as well, plus rename and permute every instrument.
    anchor = next(f for f in universe.frames if prices.dates[f.day]>=pd.Timestamp("2022-06-01"))
    k = anchor.day
    perm = np.random.default_rng(460).permutation(len(prices.names))
    op = prices.open[:k+1,perm].copy()
    cl = prices.close[:k+1,perm].copy()
    op[-1] *= 2.
    cl[-1] *= 3.
    pseudo = np.array([f"simbolo-{j}" for j in range(len(perm))])
    altered = replace(prices,dates=prices.dates[:k+1],names=pseudo,open=op,close=cl)
    alternate_universe = prepare(altered)
    recalculated,_,_ = build(altered,alternate_universe)
    recomputed = alternate_universe.frames[-1]
    assert recomputed.day==k and k in recalculated and k in predictions
    np.testing.assert_array_equal(perm[recomputed.asset],anchor.asset)
    np.testing.assert_array_equal(recomputed.cluster,anchor.cluster)
    np.testing.assert_allclose(alternate_universe.broad_close[:-1],universe.broad_close[:k],atol=1e-12,rtol=0.)
    np.testing.assert_allclose(recomputed.x,anchor.x,atol=1e-10,rtol=0.)
    np.testing.assert_allclose(recalculated[k].individual,predictions[k].individual,atol=1e-10,rtol=0.)
    for rule in RULES.values():
        picks,_,reason,_ = select(anchor,rule,predictions[k])
        new,_,same_reason,_ = select(recomputed,rule,recalculated[k])
        assert same_reason==reason and np.array_equal(perm[new],picks)
    return dict(paniere=market,data=prices.dates[k].strftime("%Y-%m-%d"),strumenti=len(perm),verifica="PASS")


def main():
    OUT.mkdir(exist_ok=True)
    archived = pd.read_csv(ROOT/"PERSEO_U38"/"verified"/"DAILY.csv",parse_dates=["date"],float_precision="round_trip")
    base = pd.read_csv(OUT/"U38_INTERO_NAV.csv",parse_dates=["date"],float_precision="round_trip")
    u44 = pd.read_csv(OUT/"U44_INTERO_NAV.csv",parse_dates=["date"],float_precision="round_trip")
    result = defaultdict(list)
    data_audit = {}
    for market in GEO:
        prices,file = load_prices(market)
        k = prices.dates.get_loc(STUDY)
        dates = prices.dates[k:]
        print(market,prices.close.shape,"universo",flush=True)
        universe = prepare(prices)
        predictions,labels,fits = build(prices,universe)
        grade_rows,selected = grade(prices,universe,predictions,labels,k)
        for name,rows in (("COMPETENZA",grade_rows),("PREVISIONI_TOP2",selected),("FIT",fits),("RIFERIMENTO",universe.audit)):
            result[name].extend(dict(market=market,**r) for r in rows)
        data_audit[market] = dict(input=str(file.relative_to(ROOT)),start=prices.dates[0].strftime("%Y-%m-%d"),
            tradable=len(prices.names),opening_coverage=float(np.isfinite(prices.open[k:]).mean()),
            closing_coverage=float(np.isfinite(prices.close[k:]).mean()),
            activation=prices.dates[min(predictions)].strftime("%Y-%m-%d"),
            audit=causal_audit(market,prices,universe,predictions))
        print(market,"fit e invarianza verificati",flush=True)

        def record(label,bps,lag,nav,**kwargs):
            key = dict(market=market,rule=label,bps=bps,lag=lag)
            result["SINTESI"].extend(dict(key,**row,**kwargs) for row in by_period(dates,nav))
            result["NAV"].extend(dict(key,date=d,nav=v) for d,v in zip(dates,nav/nav[0]))

        for bps,lag in CASES:
            legacy = base.query('market==@market and bps==@bps and lag==@lag')
            assert np.array_equal(legacy.date.to_numpy(),dates.to_numpy())
            if (bps,lag)==CASES[0]:
                original = archived.query('market==@market and rule=="U38_STATIC"')
                np.testing.assert_array_equal(original.date,legacy.date)
                np.testing.assert_allclose(original.nav,legacy.nav,rtol=0.,atol=1e-13)
            record("U38",bps,lag,legacy.nav.to_numpy())
            if not lag:
                earlier = u44.query('market==@market and bps==@bps')
                assert np.array_equal(earlier.date.to_numpy(),dates.to_numpy())
                warm = earlier.date<earlier.activation
                np.testing.assert_allclose(earlier.loc[warm,"nav"],legacy.loc[legacy.date<earlier.activation.iloc[0],"nav"],rtol=0.,atol=1e-13)
                record("U44_LOCALE",bps,lag,earlier.nav.to_numpy())
        for label,series in (("INDICE_EQ",universe.equal_open),("INDICE_BIL",universe.broad_open)):
            record(label,0,0,series[k:])

        for label,rule in RULES.items():
            plan,audit = plans(prices,universe,predictions,rule,k)
            result["PIANI"].extend(dict(market=market,rule=label,**r) for r in audit)
            for bps,lag in CASES:
                key = dict(market=market,rule=label,bps=bps,lag=lag)
                nav,exp,pos,cluster,orders,missing = execute(prices,universe,plan,k,rule,bps,lag,solve_budget)
                result["ORDINI"].extend(dict(key,**r) for r in orders)
                result["APERTURE_MANCANTI"].extend(dict(key,**r) for r in missing)
                result["ESPOSIZIONE"].extend(dict(key,date=d,investito=e,posizioni=p,cluster_max=c) for d,e,p,c in zip(dates,exp,pos,cluster))
                record(label,bps,lag,nav,orders=len(orders),fees=sum(r["cost"] for r in orders),
                    turnover=sum(abs(r["signed_notional"])/10_000./nav[dates.get_loc(r["date"])] for r in orders),
                    average_exposure=exp.mean(),average_positions=pos.mean(),days_cash=(pos==0).sum(),
                    average_cluster_weight=cluster.mean())
        print(market,"replay completati",flush=True)

    for name,rows in result.items():
        pd.DataFrame(rows).to_csv(OUT/f"{name}.csv",index=False)
    (OUT/"QA.json").write_text(json.dumps(data_audit,indent=2)+"\n")


if __name__=="__main__":
    main()
