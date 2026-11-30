"""Equal-month prediction scores, synchronized time blocks and economic attribution."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def trimmed(series):
    valid = series.dropna()
    return valid.drop(valid.nlargest(3).index).mean() if len(valid) > 3 else np.nan


def direction_score(returns):
    return (np.sign(returns) + 1) / 2


def infer(monthly):
    full = pd.period_range("2020-01", "2026-06", freq="M")
    panel = monthly.query("period=='STORIA'").pivot(index="month", columns=["market","lag"], values="increment")
    panel = panel.reindex(full)
    x = panel.to_numpy()
    rng = np.random.default_rng(60001)
    starts = rng.integers(0, len(x), size=(8000, 13))
    indices = ((starts[:, :, None] + np.arange(6)) % len(x)).reshape(-1, len(x))
    mu = np.nanmean(x, axis=0)
    draws = np.nanmean(x[indices], axis=1)
    sd = draws.std(axis=0, ddof=1)
    t = np.quantile(np.max(np.abs((draws - mu) / sd), axis=1), .95)
    return pd.DataFrame([dict(market=m, lag=l, estimate=mu[i], low=mu[i]-t*sd[i], high=mu[i]+t*sd[i],
                              blocks=6, months=len(x), replications=len(draws))
                         for i, (m, l) in enumerate(panel.columns)])


def ranking(out):
    p = pd.read_csv(out / "COPPIE.csv", parse_dates=["date"])
    c = pd.read_csv(out / "COPERTURA.csv", parse_dates=["date"])
    p["month"] = p.date.dt.to_period("M")
    rows, months = [], []
    for (period, market), calendar in c.groupby(["period", "market"]):
        for lag in [0, 1]:
            matches = p.query("market==@market and period==@period and lag==@lag")
            use = matches.query("direction!=0 and observable").copy()
            use["win"] = direction_score(use.edge)
            use["native_win"] = direction_score(use.ret_hi - use.ret_lo)
            grouped = use.groupby("month")
            monthly = grouped.agg(n=("edge","size"), edge=("edge","mean"), increment=("inc","mean"),
                                  win=("win","mean"), native_win=("native_win","mean"))
            diff = use[use.direction < 0].groupby("month").inc.mean()
            months.extend(dict(period=period, market=market, lag=lag, month=i, **r) for i,r in monthly.to_dict("index").items())
            rows.append(dict(period=period, market=market, lag=lag, calendar=len(calendar), matched=len(matches),
                             ties=(matches.direction==0).sum(), missing=((matches.direction!=0)&~matches.observable).sum(),
                             usable=len(use), months=len(monthly), different=(use.direction<0).sum(), months_different=len(diff),
                             edge=monthly.edge.mean(), increment=monthly.increment.mean(), win=monthly.win.mean(),
                             native_win=monthly.native_win.mean(), on_disagreement=diff.mean(),
                             trim_increment=trimmed(monthly.increment), trim_edge=trimmed(monthly.edge)))
    m = pd.DataFrame(months)
    infer(m).to_csv(out / "INTERVALLI_RANK.csv", index=False)
    m.to_csv(out / "RANK_MESE.csv", index=False)
    pd.DataFrame(rows).to_csv(out / "SINTESI_RANK.csv", index=False)
    return p


def account(out, pairs):
    def read(label):
        return pd.concat([pd.read_csv(out / f"{label}_{m}.csv.gz") for m in ("USA","EU","TR")], ignore_index=True)
    slots = read("SLOT")
    raw = slots.query("status=='CAMBIO'").copy()
    raw["date"] = pd.to_datetime(raw.date)
    raw["pair"] = [tuple(sorted([a,b])) for a,b in zip(raw.old,raw.challenger)]
    p = pairs.copy()
    p["pair"] = [tuple(sorted([a,b])) for a,b in zip(p.hi,p.lo)]
    raw = raw.merge(p[["market","date","pair","lag","hi","lo","direction","ret_hi","ret_lo","edge"]],
                    on=["market","date","pair"],validate="m:m")
    assert len(raw) == 2 * slots.status.eq("CAMBIO").sum()
    for k, g in raw.groupby(["market","bps","role","date"]):
        assert len(g) == 2 and set(g.lag) == {0,1}
    assert ((raw.direction>0)==raw.challenger.eq(raw.hi)).all()
    raw.drop(columns="pair").to_csv(out / "CAMBI_E_ESITI.csv", index=False)
    cov = slots.groupby(["market","bps","role","status"]).size().rename("months")
    cov.to_csv(out / "COPERTURA_SLOT.csv")
    books = read("CONTI")
    nav = read("NAV")
    nav["date"] = pd.to_datetime(nav.date)
    schedule = pd.read_csv(out / "COPERTURA.csv", parse_dates=["date", "end"]).query("period == 'STORIA'")
    counts, stress, month_rows = [], [], []
    for key, frame in nav.groupby(["market","bps","lag","slip","confirm","layer"]):
        market, bps, lag, slip, confirm, layer = key
        wide = frame.pivot(index="date", columns="role", values="nav")
        cal = schedule[schedule.market.eq(market)].sort_values("date")
        ends = pd.DatetimeIndex([*cal.date, cal.end.iloc[-1]])
        assert ends[0] == wide.index[0] and ends[-1] == wide.index[-1] and ends.is_unique
        marks = wide.loc[ends].copy()
        marks.index = marks.index.to_period("M")
        monthly = np.log(marks.shift(-1)/marks).iloc[:-1]
        years = (wide.index[-1] - wide.index[0]).days / 365.2425
        base = np.exp(monthly.U44.sum()/years) - 1
        np.testing.assert_allclose(np.exp(monthly.sum()), wide.iloc[-1]/wide.iloc[0], atol=1e-13)
        for role in ("A","B"):
            delta = monthly[role] - monthly.U44
            best = delta[delta>0].nlargest(3)
            reduced = np.expm1((monthly[role].sum()-best.sum())/years)-base
            opts = dict(market=market, bps=bps, lag=lag, slip=slip, confirm=confirm, layer=layer, role=role)
            book = books
            for col, value in opts.items():
                book = book[book[col].eq(value)]
            b, = book.itertuples(index=False)
            np.testing.assert_allclose(np.expm1(monthly[role].sum()/years)-base, b.delta_cagr, atol=2e-13)
            stress.append(dict(opts, delta_cagr=b.delta_cagr, delta_dd=b.delta_dd, omit_best3=reduced,
                               excess_log_ann=delta.sum()/years))
            month_rows.extend(dict(opts, month=k, delta_log=v) for k,v in delta.items())
    stress = pd.DataFrame(stress)
    stress.to_csv(out / "ROBUSTEZZA_CONTO.csv", index=False)
    pd.DataFrame(month_rows).to_csv(out / "CONTO_MESE.csv", index=False)
    for market in ("USA","EU","TR"):
        for role in ("A","B"):
            changes = raw.query("market==@market and role==@role and bps==15 and lag==0").set_index("date")
            s = stress.query("market==@market and role==@role and bps==15 and lag==0").set_index("layer")
            target, risk, no_stop, actual = (s.loc[x] for x in
                ("SOLO_TARGET_LORDO", "RISCHIO_LORDO", "SENZA_STOP", "U44_COMPLETO"))
            counts.append(dict(market=market, role=role, switches=len(changes), measured=changes.edge.count(),
                               win=(changes.edge>0).sum(), raw_log=changes.edge.mean(), median=changes.edge.median(),
                               raw_omit3=trimmed(changes.edge), delta_full=actual.delta_cagr, delta_no_stop=no_stop.delta_cagr,
                               delta_target=target.delta_cagr, delta_risk_gross=risk.delta_cagr,
                               macro_interaction=risk.delta_cagr-target.delta_cagr,
                               costs_interaction=no_stop.delta_cagr-risk.delta_cagr,
                               stop_interaction=actual.delta_cagr-no_stop.delta_cagr,
                               stop_interaction_ann_log=actual.excess_log_ann-no_stop.excess_log_ann,
                               delta_full_omit3=actual.omit_best3))
    pd.DataFrame(counts).to_csv(out / "ATTRIBUZIONE.csv", index=False)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    account(opt.out, ranking(opt.out))
