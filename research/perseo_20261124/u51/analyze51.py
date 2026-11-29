"""Paired prequential and full-account comparisons for the broadened ranking."""

import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from run51 import OUT, REPLAYS, SINGLES
from history51 import CLUSTER, NATIVE, TICKER

sys.path.insert(0, str(Path("u48_ranking").resolve()))
from analyze48 import KEY, intervals


ESTIMATES = ("count", "estimate", "lower", "upper", "sim_lower", "sim_upper", "without_top3")


def monthly_index(data):
    return data.reindex(pd.period_range(data.index[0], data.index[-1], freq="M"))


def rank_report(quality):
    q = quality.assign(month=quality.date.dt.to_period("M"))
    columns = ["first_return", "pair_return", "concordance", "spearman"]
    first = q.pivot(index=["market", "month"], columns="rule", values="first")
    second = q.pivot(index=["market", "month"], columns="rule", values="second")
    picked = q.groupby(["market", "rule"]).agg(dates=("date", "size"), first_measured=("first_return", "count"),
        pair_measured=("pair_return", "count"), first_return=("first_return", "mean"), pair_return=("pair_return", "mean"),
        concordance=("concordance", "mean"), spearman=("spearman", "mean"))
    for geo, row in first.groupby(level="market"):
        pair = second.loc[geo]
        row = row.droplevel("market")
        for rule in (NATIVE, CLUSTER, TICKER):
            picked.loc[(geo, rule), "different_first"] = int((row[rule] != row[NATIVE]).sum())
            picked.loc[(geo, rule), "different_pair"] = sum({a, b} != {c, d} for a, b, c, d in
                zip(row[rule], pair[rule], row[NATIVE], pair[NATIVE]))
    picked.to_csv(OUT / "SINTESI_RANK.csv")
    shared = q.pivot(index="month", columns=["market", "rule"], values="pair_return").dropna().index
    q[q.month.isin(shared)].groupby(["market", "rule"])[["first_return", "pair_return", "oracle_first", "oracle_pair"]].mean().to_csv(
        OUT / "MARGINE_ORACLE_COMUNE.csv")
    report = []
    for label, block in (("TUTTI", q), ("COMUNI", q[q.month.isin(shared)])):
        for metric in columns:
            z = monthly_index(block.pivot(index="month", columns=["market", "rule"], values=metric))
            for control, against in ((NATIVE, (CLUSTER, TICKER)), (CLUSTER, (TICKER,))):
                fresh = z.loc[:, z.columns.get_level_values("rule").isin(against)]
                spread = fresh.sub(z.xs(control, axis=1, level="rule"), axis=1, level="market")
                report.extend((*row, label, metric, control) for row in intervals(spread, 1.))
    pd.DataFrame(report, columns=["market", "rule", *ESTIMATES, "scope", "metric", "comparator"]).to_csv(
        OUT / "INTERVALLI_RANK.csv", index=False)
    return len(shared)


def account_report(nav):
    stop = nav.date.max()
    months = nav.date.where(nav.date < stop, stop - pd.Timedelta(days=1)).dt.to_period("M")
    levels = nav.assign(month=months).groupby(KEY + ["month"]).nav.last().pipe(np.log)
    change = (levels - levels.groupby(level=KEY).shift(fill_value=0.)).rename("return").reset_index()
    rows = []
    for condition, block in change.groupby(KEY[2:]):
        q = block.pivot(index="month", columns=["market", "rule"], values="return")
        assert len(q) == 78
        comparisons = [("U44", REPLAYS), (NATIVE, (CLUSTER, TICKER)), (CLUSTER, (TICKER,))]
        for native, cluster, ticker in zip(SINGLES[NATIVE], SINGLES[CLUSTER], SINGLES[TICKER]):
            comparisons.extend(((native, (cluster, ticker)), (cluster, (ticker,))))
        for control, included in comparisons:
            fresh = q.loc[:, q.columns.get_level_values("rule").isin(included)]
            spread = fresh.sub(q.xs(control, axis=1, level="rule"), axis=1, level="market")
            rows.extend((*row, *condition, control) for row in intervals(spread, 12.))
    pd.DataFrame(rows, columns=["market", "rule", *ESTIMATES, *KEY[2:], "comparator"]).to_csv(
        OUT / "INTERVALLI_CONTO.csv", index=False)


def main():
    def read(name, **kwargs):
        return pd.read_csv(OUT / f"{name}.csv", float_precision="round_trip", **kwargs)

    dates = ["date", "cutoff", "rank_known", "trained_through", "maturity"]
    quality = read("QUALITA", parse_dates=dates)
    predictions = read("PREVISIONI", parse_dates=dates)
    plans = read("SCELTE", parse_dates=["date", "known"])
    replay = read("NAV", parse_dates=["date"])
    full = read("CONTI").query('period=="INTERO"').set_index(KEY)
    for p in (quality, predictions):
        assert (p.cutoff < p.date).all() and (p.rank_known < p.date).all()
        assert (p.trained_through < p.date).all() and (p.maturity > p.date).all() and p.months.between(24, 48).all()
    assert quality.groupby(["market", "date"]).size().eq(3).all()
    assert predictions.groupby(["market", "date"]).size().between(2, 10).all()
    assert (plans.known < plans.date).all() and (plans.chosen_a != plans.chosen_b).all()
    assert not plans.loc[plans.rule.str.endswith("_SOLO_A"), "changed_b"].any()
    assert not plans.loc[plans.rule.str.endswith("_SOLO_B"), "changed_a"].any()
    assert plans.groupby(["market", "date", "bps"]).size().eq(len(REPLAYS)).all()
    for key, group in replay.groupby(KEY):
        n = group.nav.to_numpy()
        assert n[0] == 1. and (n > 0).all() and group.date.is_monotonic_increasing and group.date.is_unique
        start, end = group.date.iloc[[0, -1]]
        assert (start, end) == (pd.Timestamp("2020-01-02"), pd.Timestamp("2026-07-01"))
        years = (end - start).days / 365.2425
        np.testing.assert_allclose([n[-1]**(1/years)-1., (n/np.maximum.accumulate(n)-1.).min()],
                                  full.loc[key, ["cagr", "maxdd"]].to_numpy(float), rtol=0., atol=1e-12)
    changed = plans.assign(both=plans.changed_a & plans.changed_b).groupby(["market", "bps", "rule"]).agg(
        dates=("date", "size"), first=("changed_a", "sum"), second=("changed_b", "sum"), both=("both", "sum"))
    changed.to_csv(OUT / "SINTESI_CAMBI.csv")
    shared = rank_report(quality)
    account_report(replay)
    error = float(full[["cash_error", "unit_error"]].max().max())
    assert error < 1e-9
    qa = dict(status="PASS", accounts=len(full), forecasts=len(predictions), ranking_dates=len(quality)//3,
              shared_rank_months=shared, parity_cases_U44=6, max_account_error=error)
    (OUT / "QA_FINALE.json").write_text(json.dumps(qa, indent=2) + "\n")
    print(qa)


if __name__ == "__main__":
    main()
