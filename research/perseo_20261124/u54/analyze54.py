"""Audit U54 accounts and estimate matched effects with synchronized month blocks."""

import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from run54 import CASES, GEO, HORIZONS, OUT, RULES
from run46 import statistics

sys.path[:0] = [str(Path(p).resolve()) for p in ("u52_conferma_coppia", "u48_ranking")]
from analyze48 import KEY, intervals
from analyze52 import month_returns

STATS = ["n", "edge", "lower", "upper", "sim_lower", "sim_upper", "without_top3"]
START, END = pd.to_datetime(["2020-01-02", "2026-07-01"])


def read(table, dates=None):
    return pd.read_csv(OUT / f"{table}.csv", parse_dates=dates, float_precision="round_trip")


def account_analysis(nav):
    monthly = month_returns(nav)
    panel = monthly.pivot(index="month", columns=KEY, values="ret")
    assert len(panel) == 78 and panel.notna().all().all()
    controls = panel.xs("U44", axis=1, level="rule")
    candidates = panel.drop(columns="U44", level="rule")
    reference = controls.reindex(columns=candidates.columns.droplevel("rule"))
    delta = candidates - reference.set_axis(candidates.columns, axis=1)
    assert delta.shape[1] == len(GEO) * len(CASES) * len(RULES)
    pd.DataFrame(intervals(delta, 12.), columns=[*KEY, *STATS]).to_csv(
        OUT / "INTERVALLI_CONTO.csv", index=False)
    years = (END - START).days / 365.2425
    concentration = []
    for key, edge in delta.items():
        market, _, *scenario = key
        before = controls[(market, *scenario)].sum()
        removed = edge[edge.gt(0.)].nlargest(3)
        net = np.expm1((before + edge.sum() - removed.sum()) / years) - np.expm1(before / years)
        concentration.append(dict(zip(KEY, key), removed_delta=removed.sum(), delta_cagr=net,
                                  months=";".join(str(m) for m in removed.index)))
    pd.DataFrame(concentration).to_csv(OUT / "CONCENTRAZIONE.csv", index=False)


def event_analysis(events):
    wide = events.pivot(index=["market", "date", "horizon"], columns="rule", values="delta_log_nav")
    assert set(wide.columns) == set(RULES) and wide.notna().all().all()
    wide["CONFERMA_VS_ATTESA_1"] = wide.CONFERMA_1_3 - wide.ATTESA_1
    wide["CONFERMA_VS_ATTESA_3"] = wide.CONFERMA_1_3 - wide.ATTESA_3
    long = wide.stack().rename("edge").reset_index()
    assert len(long) == len(wide) * 5
    estimates = []
    synopsis = []
    for horizon, frame in long.groupby("horizon"):
        frame = frame.assign(month=frame.date.dt.to_period("M"))
        panel = frame.pivot_table(index="month", columns=["market", "rule"], values="edge")
        panel = panel.reindex(pd.period_range(START, END - pd.Timedelta(days=1), freq="M"))
        estimates.extend((*row, horizon) for row in intervals(panel, 1.))
        for (market, rule), group in frame.groupby(["market", "rule"]):
            val = group.edge
            positives = val[val.gt(0.)].nlargest(3)
            synopsis.append(dict(market=market, rule=rule, horizon=horizon, events=len(group),
                                 months=group.month.nunique(), mean=val.mean(), median=val.median(),
                                 hit_rate=val.gt(0.).mean(), without_top3=val.drop(positives.index).mean()))
    pd.DataFrame(estimates, columns=["market", "rule", *STATS, "horizon"]).to_csv(
        OUT / "INTERVALLI_EVENTI.csv", index=False)
    pd.DataFrame(synopsis).to_csv(OUT / "SINTESI_EVENTI.csv", index=False)
    coverage = []
    anchor = events[events.rule.eq("CONFERMA_1_3") & events.horizon.eq(21)]
    for market, group in anchor.groupby("market"):
        group = group.sort_values("date")
        overlap = group.date.shift(-1).lt(group.maturity)
        coverage.append(dict(market=market, total=len(group), deep=int(group.stop_depth.le(-.08).sum()),
                             overlapped=int(overlap.sum()), signal=int(group.reason.eq("CONFERMA").sum()),
                             censored_buy=int(group.order.isna().sum())))
    pd.DataFrame(coverage).to_csv(OUT / "COPERTURA_EVENTI.csv", index=False)


def main():
    nav = read("NAV", ["date"])
    full = read("CONTI").query('period == "INTERO"').set_index(KEY)
    results = nav.groupby(KEY)
    assert results.ngroups == len(full) == 48
    for key, frame in results:
        values = frame.nav.to_numpy()
        assert values[0] == 1. and np.isfinite(values).all() and (values > 0.).all()
        assert frame.date.is_monotonic_increasing and frame.date.is_unique
        assert (frame.date.iloc[0], frame.date.iloc[-1]) == (START, END)
        inferred = statistics(frame.date.to_list(), values)
        np.testing.assert_allclose([inferred["cagr"], inferred["maxdd"]],
                                   full.loc[key, ["cagr", "maxdd"]].to_numpy(float), atol=1e-12, rtol=0.)
    account_analysis(nav)
    applications = read("ATTESA", ["date", "stop", "release", "order"])
    assert not applications.duplicated(KEY + ["date"]).any()
    assert applications.wait.between(1, 3).all() and (applications.stop < applications.date).all()
    assert (applications.release.isna() | applications.release.gt(applications.date)).all()
    assert (applications.order.isna() | applications.order.ge(applications.release)).all()
    counts = applications.groupby(KEY).size().reindex(full.index, fill_value=0)
    np.testing.assert_array_equal(counts, full.adopted)
    events = read("EVENTI", ["date", "stop", "maturity", "release", "order"])
    assert set(events.horizon) == set(HORIZONS)
    assert (events.stop < events.date).all() and (events.date < events.release).all()
    assert (events.release < events.maturity).all() and events.wait.between(1, 3).all()
    assert (events.order.isna() | events.order.ge(events.release)).all()
    assert not events.duplicated(["market", "date", "rule", "horizon"]).any()
    event_analysis(events)
    error = float(full[["cash_error", "unit_error"]].max().max())
    qa = json.loads((OUT / "QA.json").read_text())
    assert qa["parity"] == 12 and error < 1e-9
    n_events = len(events) // (len(RULES) * len(HORIZONS))
    assert n_events == sum(qa["paired"].values()) and qa["signal_checks"] > 0
    qa.update(status="PASS", accounts=len(full), paired_states=n_events,
              paired_paths=n_events * (len(RULES) + 1), actions=len(applications), max_accounting_error=error)
    (OUT / "QA_FINALE.json").write_text(json.dumps(qa, indent=2) + "\n")
    print(qa)


if __name__ == "__main__":
    main()
