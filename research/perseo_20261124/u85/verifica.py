"""Recompute U84/U85 summaries from saved NAVs and verify actual per-order fees."""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "u84/results"
OUT = HERE / "results"


def metrics(series):
    growth = series.iloc[-1] / series.iloc[0]
    years = (series.index[-1]-series.index[0]).days/365.25
    return growth**(1/years)-1, (series/series.cummax()-1).min(), growth-1


def checks(curves, orders, reference, audit, market):
    for (bps,mode), rows in curves.groupby(["bps","mode"]):
        nav = rows.set_index("date").nav.sort_index()
        assert nav.index.is_unique and nav.index.is_monotonic_increasing and (nav > 0).all()
        group = orders[(orders.bps==bps) & (orders["mode"]==mode)]
        assert len(group)==audit.at[(market,bps,mode),"orders"]
        np.testing.assert_allclose(group.cost,1+group.notional.abs()*bps/10000,rtol=2e-10)
        values=reference.loc[(market,bps,mode)]
        for label, (start,end) in {
            "intero":(None,None), "2020-23":(None,"2024-01-02"),
            "attivo":("2022",None), "2024+":("2024",None), "lug26+":("2026-07-01",None)
        }.items():
            if label in values.index:
                np.testing.assert_allclose(metrics(nav.loc[start:end]),values.loc[label,["cagr","maxdd","total"]].to_numpy(dtype=float),
                                           rtol=2e-8,atol=2e-9)
    return len(curves.groupby(["bps","mode"]))


def run():
    tested=[]
    for suffix in ["","_B","_C"]:
        ref=pd.read_csv(OLD/("SINTESI"+suffix+".csv")).set_index(["market","bps","mode","window"]).sort_index()
        audit=pd.read_csv(OLD/("AUDIT"+suffix+".csv")).set_index(["market","bps","mode"])
        for market in ["USA","EU","TR"]:
            base=OLD/"replay"
            nav=pd.read_csv(base/f"NAV_{market}{suffix}.csv.xz",parse_dates=["date"])
            orders=pd.read_csv(base/f"ORDINI_{market}{suffix}.csv.xz")
            tested.append(("U84"+suffix,market,checks(nav,orders,ref,audit,market)))
    def renamed(name,**kwargs):
        return pd.read_csv(OUT/name,**kwargs).rename(columns={"model":"mode","fee":"cost"})
    ref=renamed("SINTESI.csv").set_index(["market","bps","mode","window"]).sort_index()
    audit=renamed("AUDIT.csv").set_index(["market","bps","mode"])
    nav=renamed("NAV.csv.gz",parse_dates=["date"])
    orders=renamed("ORDINI.csv.gz")
    for market in ["USA","EU","TR"]:
        tested.append(("U85",market,checks(nav[nav.market==market],orders[orders.market==market],ref,audit,market)))
    pd.DataFrame(tested,columns=["family","market","verified_accounts"]).to_csv(OUT/"RISCONTRO.csv",index=False)

    p=pd.read_csv(OUT/"PREVISIONI.csv.gz",parse_dates=["date"])
    fits=pd.read_csv(OUT/"FIT.csv",parse_dates=["cutoff","last_maturity"])
    assert (fits.last_maturity<fits.cutoff).all()
    prior=fits[fits.model=="ridge"].set_index("cutoff").prior
    p["prior"]=p.date.dt.to_period("M").dt.to_timestamp().map(prior)
    scores=[]
    for market,t in p[p.date >= "2022"].groupby("market"):
        s=t[t["sample"]].dropna(subset=["ridge","outcome","prior"])
        r2=1-((s.outcome-s.ridge)**2).sum()/((s.outcome-s.prior)**2).sum()
        scores.append((market,len(t),t.ridge.count(),(t.ridge<-.0038).sum(),t.ridge.min(),
                       len(s),r2))
    pd.DataFrame(scores,columns="market rows valid below_hurdle minimum nonoverlap_rows oos_r2".split()).to_csv(
        OUT/"DIAGNOSI_PREVISIONI.csv",index=False,float_format="%.12g")


if __name__ == "__main__":
    run()
