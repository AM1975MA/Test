"""Common-period paired attribution and forecast calibration diagnostics."""

from pathlib import Path

import numpy as np
import pandas as pd


OUT = Path(__file__).resolve().parent/"results"
GEO = ("USA","EU","TR")
COMPARISONS = (
    ("U44_LOCALE","U38"), ("TREND_2_EQ","TREND_2_ASSOLUTO"), ("TREND_2_BIL","TREND_2_EQ"),
    ("PRED_2_COMUNE","TREND_2_BIL"), ("PRED_2","PRED_2_COMUNE"), ("PRED_2","TREND_2_BIL"),
    ("PRED_4","PRED_2"), ("PRED_ADATTIVO","PRED_2"), ("PRED_ADATTIVO_VETO","PRED_ADATTIVO"),
    ("PRED_ADATTIVO_DIFESA","PRED_ADATTIVO"), ("PRED_ADATTIVO_VETO_DIFESA","PRED_ADATTIVO_VETO"),
    ("TREND_ADATTIVO_VETO","TREND_2_BIL"), ("TREND_ADATTIVO_VETO","U38"),
    ("PRED_ADATTIVO_VETO_DIFESA","U38"),
)


def samples(n,seed=460):
    rng = np.random.default_rng(seed)
    return np.concatenate([rng.integers(0,n,(4000,1))+np.arange(6) for _ in range((n+5)//6)],axis=1)[:,:n]%n


def stats(d,ix,scale):
    x = scale*d.to_numpy()[ix].mean(axis=1)
    for key,m in enumerate(d.columns):
        low,high = np.quantile(x[:,key],[.025,.975])
        a = d[m]
        yield m,scale*a.mean(),low,high,scale*a.drop(a.nlargest(3).index).mean(),int((a>0).sum())
    low,high = np.quantile(x.min(axis=1),[.025,.975])
    yield "PEGGIORE",scale*d.mean().min(),low,high,np.nan,np.nan


def paired():
    nav = pd.read_csv(OUT/"NAV.csv",parse_dates=["date"],float_precision="round_trip")
    last = nav.date.max()
    nav["month"] = nav.date.where(nav.date!=last,last-pd.Timedelta(days=1)).dt.to_period("M")
    keys = ["market","rule","bps","lag"]
    levels = nav.groupby(keys+["month"]).nav.last().pipe(np.log)
    ret = levels-levels.groupby(level=keys).shift(fill_value=0.)
    np.testing.assert_allclose(ret.groupby(level=keys).sum(),levels.groupby(level=keys).last(),rtol=0.,atol=1e-12)
    assert ret.groupby(level=keys).size().eq(78).all()
    rows = []
    for (bps,lag),g in ret.reset_index().groupby(["bps","lag"]):
        for variant,control in COMPARISONS:
            subset = g[g.rule.isin((variant,control))].pivot(index=["month","market"],columns="rule",values="nav")
            if len(subset.columns)<2:
                continue
            d = (subset[variant]-subset[control]).unstack("market").reindex(columns=GEO)
            assert not d.isna().any().any()
            for m,edge,lo,hi,without,positive in stats(d,samples(len(d)),12.):
                rows.append(dict(market=m,variant=variant,control=control,bps=bps,lag=lag,months=len(d),
                    annual_log_edge=edge,lower=lo,upper=hi,without_top3=without,positive_months=positive))
    pd.DataFrame(rows).to_csv(OUT/"APPAIATI.csv",index=False)


def forecast():
    g = pd.read_csv(OUT/"COMPETENZA.csv",parse_dates=["date","maturity"])
    assert (g.date<g.maturity).all()
    value = [c for c in g.columns if c not in ("market","model","date","maturity")]
    v = g.groupby(["market","model"])[value].mean()
    v["months"] = g.groupby(["market","model"]).size()
    v["top2_months"] = g.groupby(["market","model"]).edge_top2.count()
    v.to_csv(OUT/"SINTESI_PREVISIONI.csv")
    g["month"] = g.date.dt.to_period("M")
    pairs = (("PRED_COMUNE","TREND"),("PRED_INDIVIDUALE","TREND"),("PRED_INDIVIDUALE","PRED_COMUNE"))
    rows = []
    for measure in ("rank_ic","edge_top2"):
        table = g.pivot(index=["month","market"],columns="model",values=measure)
        for model,ref in pairs:
            d = (table[model]-table[ref]).unstack("market").reindex(columns=GEO).dropna()
            for m,edge,lo,hi,without,positive in stats(d,samples(len(d)),1.):
                rows.append(dict(market=m,model=model,reference=ref,measure=measure,months=len(d),edge=edge,lower=lo,
                    upper=hi,without_top3=without,positive_months=positive))
    pd.DataFrame(rows).to_csv(OUT/"APPAIATI_PREVISIONI.csv",index=False)


if __name__=="__main__":
    paired()
    forecast()
