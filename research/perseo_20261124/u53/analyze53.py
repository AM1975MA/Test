"""Reconcile U53 account curves and compare post-stop choices at matched openings."""

import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from run53 import CASH, GEO, HORIZONS, MATCH, NATIVE, OUT, RELATIVE, RULES

sys.path[:0] = [str(Path(folder).resolve()) for folder in
               ("u52_conferma_coppia", "u51_ranking_integrale", "u48_ranking")]
from analyze48 import KEY, intervals
from analyze52 import month_returns
from run46 import statistics

STATS = ("n", "edge", "lower", "upper", "sim_lower", "sim_upper", "without_top3")
START = pd.Timestamp("2020-01-02")
END = pd.Timestamp("2026-07-01")


def account_checks(nav, full):
    for key, frame in nav.groupby(KEY):
        values = frame.nav.to_numpy()
        assert values[0] == 1. and np.isfinite(values).all() and (values > 0).all()
        assert frame.date.is_monotonic_increasing and frame.date.is_unique
        assert (frame.date.iloc[0], frame.date.iloc[-1]) == (START, END)
        result = statistics(frame.date.to_list(), values)
        np.testing.assert_allclose(
            [result["cagr"], result["maxdd"]], full.loc[key, ["cagr", "maxdd"]].to_numpy(float),
            atol=1e-12, rtol=0.)
    assert nav.groupby(KEY).ngroups == len(full) == 60
    maximum = float(full[["cash_error", "unit_error"]].max().max())
    assert maximum < 1e-9 and (full.adopted <= full.planned).all()
    return maximum


def account_intervals(nav):
    estimates = []
    concentration = []
    years = (END - START).days / 365.2425
    monthly = month_returns(nav)
    for conditions, period in monthly.groupby(KEY[2:]):
        panel = period.pivot(index="month", columns=["market", "rule"], values="ret")
        assert len(panel) == 78
        control = panel.xs("U44", axis=1, level="rule")
        edges = panel.drop(columns="U44", level="rule").sub(control, axis=1, level="market")
        estimates.extend((*row, *conditions) for row in intervals(edges, 12.))
        for (market, rule), series in edges.items():
            base = control[market].sum()
            optimistic = series[series > 0].nlargest(3)
            revised = np.expm1((base + series.sum() - optimistic.sum()) / years)
            concentration.append(dict(zip(KEY, (market, rule, *conditions)),
                omitted=";".join(str(m) for m in optimistic.index),
                cagr_without_top3=revised, delta_cagr_without_top3=revised - np.expm1(base / years)))
    pd.DataFrame(estimates, columns=["market", "rule", *STATS, *KEY[2:]]).to_csv(
        OUT / "INTERVALLI_CONTO.csv", index=False)
    pd.DataFrame(concentration).to_csv(OUT / "CONCENTRAZIONE.csv", index=False)


def event_intervals(events):
    key = ["market", "date", "horizon"]
    outcomes = events.pivot(index=key, columns="rule", values="delta_log_nav")
    assert outcomes.notna().all().all() and set(outcomes.columns) == set(RULES)
    outcomes["PLACEBO"] = events[events.rule.eq(RELATIVE)].set_index(key).placebo
    contrasts = {
        "NATIVO-VS-U44": outcomes[NATIVE],
        "FORZA-VS-U44": outcomes[RELATIVE],
        "SIMILE-VS-U44": outcomes[MATCH],
        "CASH-VS-U44": outcomes[CASH],
        "NATIVO-VS-SIMILE": outcomes[NATIVE] - outcomes[MATCH],
        "FORZA-VS-SIMILE": outcomes[RELATIVE] - outcomes[MATCH],
        "FORZA-VS-NATIVO": outcomes[RELATIVE] - outcomes[NATIVE],
        "FORZA-VS-PLACEBO": outcomes[RELATIVE] - outcomes.PLACEBO,
        "NATIVO-VS-CASH": outcomes[NATIVE] - outcomes[CASH],
        "FORZA-VS-CASH": outcomes[RELATIVE] - outcomes[CASH],
    }
    table = pd.DataFrame(contrasts).stack().rename("edge").rename_axis(index=[*key, "test"]).reset_index()
    rows = []
    estimates = []
    for horizon, frame in table.groupby("horizon"):
        month = frame.date.dt.to_period("M")
        panel = frame.assign(month=month).pivot_table(index="month", columns=["market", "test"], values="edge")
        panel = panel.reindex(pd.period_range("2020-01", "2026-06", freq="M"))
        panel = panel.loc[:, panel.count() >= 4]
        estimates.extend((*row, horizon) for row in intervals(panel, 1.))
        for (market, test), group in frame.groupby(["market", "test"]):
            values = group.edge
            top = values[values > 0].nlargest(3)
            rows.append(dict(market=market, test=test, horizon=horizon, events=len(values),
                             months=group.date.dt.to_period("M").nunique(), mean=values.mean(),
                             median=values.median(), hit=values.gt(0.).mean(),
                             without_top3=values.drop(index=top.index).mean()))
    pd.DataFrame(rows).to_csv(OUT / "SINTESI_EVENTI.csv", index=False)
    pd.DataFrame(estimates, columns=["market", "test", *STATS, "horizon"]).to_csv(
        OUT / "INTERVALLI_EVENTI.csv", index=False)
    return outcomes


def main():
    def read(name, dates=None):
        return pd.read_csv(OUT / f"{name}.csv", parse_dates=dates, float_precision="round_trip")

    nav = read("NAV", ["date"])
    full = read("CONTI").query('period == "INTERO"').set_index(KEY)
    error = account_checks(nav, full)
    account_intervals(nav)
    events = read("EVENTI", ["date", "known", "last_close", "stop", "maturity", "next_month"])
    assert set(events.horizon) == set(HORIZONS) and set(events.market) == set(GEO)
    assert (events.known <= events.last_close).all() and (events.last_close < events.date).all()
    assert (events.stop < events.date).all() and (events.date < events.maturity).all()
    assert events.match_correlation.ge(.70).all() and events.match_vol_ratio.between(2/3, 1.50).all()
    assert events.weight.between(0, 1, inclusive="right").all()
    assert (events.deep == events.stop_depth.le(-.08 + 1e-12)).all()
    assert not events.duplicated(["market", "date", "horizon", "rule"]).any()
    computed = event_intervals(events)
    applications = read("APPLICAZIONI", ["date", "stop"])
    assert (applications.stop < applications.date).all()
    assert not applications.duplicated(KEY + ["date"]).any()
    counts = applications.groupby(KEY).size().reindex(full.index, fill_value=0)
    np.testing.assert_array_equal(counts, full.adopted)
    coverage = []
    for market, context in events[events.rule.eq(NATIVE)].groupby("market"):
        operations = context[context.horizon.eq(21)].sort_values("date")
        overlap = (operations.date.shift(-1) < operations.maturity).sum()
        for horizon, group in context.groupby("horizon"):
            coverage.append(dict(market=market, horizon=horizon, events=len(group),
                                 overlap_21_next=int(overlap), deep=int(group.deep.sum()),
                                 crossed_monthly=int(group.next_month.lt(group.maturity).sum()),
                                 average_weight=group.weight.mean(), oracle=group.oracle.mean(),
                                 placebo=int(group.placebo.notna().sum())))
    pd.DataFrame(coverage).to_csv(OUT / "SINTESI_COPERTURA.csv", index=False)
    qa = dict(status="PASS", accounts=len(full), markets=list(GEO), account_parity_u52=12,
              event_states=len(computed) // len(HORIZONS), stock_branches=len(read("ROSA")) // len(HORIZONS),
              max_account_error=error, account_interventions=len(applications), realized_paths=len(computed) // len(HORIZONS))
    (OUT / "QA_FINALE.json").write_text(json.dumps(qa, indent=2) + "\n")
    print(qa, flush=True)


if __name__ == "__main__":
    main()
