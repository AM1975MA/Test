"""One graded reserve policy on the original U44 account. See CONFERME.md."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"u75"))
from conti import CASES, FULL, planned, simulate, targets
from dati import curves, read
from studio import stats

OUT = HERE / "results"
U75 = HERE.parent / "u75"


def reserve(row):
    if not row.corr >= .8 or not np.isfinite(row.broad_trend):
        return FULL
    confirmations = 2 if row.confirmed else int(row.local_a or row.local_b)
    cash_or_index = (2 - confirmations) * .25
    return 1 - cash_or_index, cash_or_index if row.broad_trend > 0 else 0.


def run():
    navs = curves()
    signals = read(U75 / "SEGNALI.csv", parse_dates=["date","known","local_known"])
    prices = read(U75 / "BENCHMARK.csv.gz", parse_dates=["date"])
    reference = read(U75 / "SINTESI.csv")
    results, daily, decisions, monthly = [], [], [], []
    for (market, bps), nav in navs.items():
        local = signals.query('market == @market and bps == @bps').sort_values("date")
        assert (local.local_known <= local.known).all() and (local.known < local.date).all()
        benchmark = prices[prices.market == market].set_index("date").open
        for case in (c for c in CASES if c.fee == bps):
            policy = {}
            for row in local.itertuples():
                idx = nav.index.get_loc(row.date) + case.delay
                if idx < len(nav):
                    weights = reserve(row)
                    policy[nav.index[idx]] = (row.known, weights)
                    if case.name == "BASE":
                        original = targets(row)["CONFERMA"]
                        decisions.append([market, row.date, row.known, row.corr, row.confirmed,
                                          row.local_a, row.local_b, original[0], *weights])
            for method in ["U44","CONFERMA","GRADUALE"]:
                schedule = policy if method=="GRADUALE" else planned(local,nav.index,method,case.delay)
                book = simulate(nav, benchmark, schedule, case)
                summary = stats(book.nav)
                if method != "GRADUALE":
                    expected = reference.query('market==@market and case==@case.name and method==@method and window=="INTERO"').iloc[0]
                    np.testing.assert_allclose([summary[k] for k in ("cagr","maxdd")],
                                               [expected.cagr,expected.maxdd],atol=1e-10)
                for window, start in [("intero","2020"),("2024+","2024"),("lug26+","2026-07-01")]:
                    sample = book.loc[start:]
                    results.append(dict(market=market,case=case.name,method=method,window=window,
                                        **stats(sample.nav), trades=int(sample.fee.iloc[:-1].gt(0).sum())))
                daily.append(book[["nav","fee","active_u44","active_benchmark"]].reset_index().assign(
                    method=method,market=market,case=case.name))
                if case.name=="BASE":
                    cycle = book.nav.reindex(local.date)
                    for day,ret in cycle.pct_change().dropna().items():
                        monthly.append((day.to_period("M"),market,method,ret))
    dec = pd.DataFrame(decisions,columns="market date known corr confirmed local_a local_b u75 core benchmark".split())
    dec.to_csv(OUT/"RISERVA_DECISIONI.csv",index=False)
    pd.DataFrame(results).to_csv(OUT/"RISERVA_SINTESI.csv",index=False,float_format="%.12g")
    pd.concat(daily).to_csv(OUT/"RISERVA_NAV.csv.gz",index=False,float_format="%.12g",compression={"method":"gzip","mtime":0})
    m = pd.DataFrame(monthly,columns=["period","market","method","ret"])
    panel = np.log1p(m.pivot(index="period",columns=["market","method"],values="ret").sort_index())
    assert len(panel)==82 and np.isfinite(panel).all().all()
    rng = np.random.default_rng(85075)
    draws = ((rng.integers(0,82,(10000,14))[:,:,None]+np.arange(6))%82).reshape(10000,-1)[:,:82]
    exponent = 365.25 / (pd.Timestamp("2026-11-02")-pd.Timestamp("2020-01-02")).days
    growth = np.expm1(panel.values[draws].sum(axis=1)*exponent)
    observed = np.expm1(panel.values.sum(axis=0)*exponent)
    intervals=[]
    for market in ("USA","EU","TR"):
        idx = panel.columns.get_loc((market,"GRADUALE"))
        for ref in ("U44","CONFERMA"):
            ix = panel.columns.get_loc((market,ref))
            d=growth[:,idx]-growth[:,ix]
            intervals.append((market,ref,observed[idx]-observed[ix],*np.quantile(d,[.025,.975])))
    pd.DataFrame(intervals,columns=["market","ref","delta","low95","high95"]).to_csv(
        OUT/"RISERVA_INTERVALLO.csv",index=False,float_format="%.12g")


if __name__ == "__main__":
    run()
