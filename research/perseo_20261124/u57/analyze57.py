"""Validate U57 and quantify paired effects against U44 and matched controls."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from run57 import DUAL, KEEP, MARGIN, MARKETS, OPPOSITE, OUT, RULES

KEY = ["market", "rule", "bps", "lag", "slip", "confirm"]
BEGIN, END = pd.to_datetime(["2020-01-02", "2026-07-01"])
INTERVALS = ["n", "effect", "lower", "upper", "sim_lower", "sim_upper"]


def block_interval(panel, scale):
    """Synchronized circular resampling preserving six consecutive months."""
    n = len(panel)
    starts = np.random.default_rng(5706).integers(0, n, size=(5000, (n + 5) // 6, 1))
    ix = ((starts + np.arange(6)) % n).reshape(5000, -1)[:, :n]
    a = panel.to_numpy(float)
    sampled = a[ix]
    count = np.isfinite(sampled).sum(axis=1)
    boot = scale * np.divide(np.nansum(sampled, axis=1), count,
                             out=np.full(count.shape, np.nan), where=count > 0)
    mean = scale * np.nanmean(a, axis=0)
    sd = np.nanstd(boot, axis=0, ddof=1)
    usable = sd > 1e-12
    if usable.any():
        tests = np.abs((boot[:, usable] - mean[usable]) / sd[usable])
        ok = np.isfinite(tests).any(axis=1)
        critical = np.quantile(np.nanmax(tests[ok], axis=1), .95)
    else:
        critical = 0.
    lo, hi = np.nanquantile(boot, [.025, .975], axis=0)
    for j, key in enumerate(panel.columns):
        yield (*key, int(np.isfinite(a[:, j]).sum()), mean[j], lo[j], hi[j],
               mean[j] - critical * sd[j], mean[j] + critical * sd[j])


def curves(data):
    nav = pd.read_csv(data / "NAV.csv", parse_dates=["date"], float_precision="round_trip")
    report = pd.read_csv(data / "CONTI.csv", float_precision="round_trip")
    full = report.query('period=="INTERO"').set_index(KEY)
    assert len(full) == 48
    years = (END - BEGIN).days / 365.2425
    for key, group in nav.groupby(KEY):
        assert (group.date.iloc[0], group.date.iloc[-1]) == (BEGIN, END)
        assert group.date.is_monotonic_increasing and group.date.is_unique
        px = group.nav.to_numpy()
        assert px[0] == 1 and (px > 0).all() and np.isfinite(px).all()
        value = [px[-1] ** (1 / years) - 1, (px / np.maximum.accumulate(px) - 1).min()]
        np.testing.assert_allclose(value, full.loc[key, ["cagr", "maxdd"]].to_numpy(float),
                                   atol=1e-13, rtol=0.)
    month = nav.date.where(nav.date.lt(END), END-pd.Timedelta(days=1)).dt.to_period("M")
    level = nav.assign(month=month).groupby(KEY+["month"]).nav.last().pipe(np.log)
    change = (level - level.groupby(level=KEY).shift(fill_value=0.)).rename("log_return").reset_index()
    panel = change.pivot(index="month", columns=KEY, values="log_return")
    assert len(panel) == 78 and panel.notna().all().all()
    control = panel.xs(KEEP, axis=1, level="rule")
    alternatives = panel.drop(columns=KEEP, level="rule")
    delta = alternatives - control.reindex(columns=alternatives.columns.droplevel("rule")).set_axis(
        alternatives.columns, axis=1)
    assert delta.shape[1] == 36
    pd.DataFrame(block_interval(delta, 12.), columns=[*KEY, *INTERVALS]).to_csv(
        data / "INTERVALLI_CONTO.csv", index=False)
    sensitivity = []
    for key, edge in delta.items():
        m, _, *scenario = key
        base = control[(m, *scenario)].sum()
        removed = edge[edge.gt(0)].nlargest(3)
        cagr = np.expm1((base + edge.sum() - removed.sum()) / years)
        sensitivity.append(dict(zip(KEY, key), omitted_months="|".join(str(x) for x in removed.index),
                                delta_cagr=cagr - np.expm1(base / years)))
    pd.DataFrame(sensitivity).to_csv(data / "CONCENTRAZIONE.csv", index=False)
    actions = pd.read_csv(data / "INTERVENTI.csv", parse_dates=["date", "known", "original"])
    np.testing.assert_array_equal(actions.groupby(KEY).size().reindex(full.index, fill_value=0), full.sessions)
    assert actions.known.lt(actions.original).all() and actions.original.le(actions.date).all()
    assert actions.cap.lt(1).all() and actions.margin.ge(.03).all()
    assert actions.new_weight.gt(actions.old_weight).all()
    np.testing.assert_allclose(actions.new_weight, actions.gross_before, atol=1e-13, rtol=0)
    vote = actions.rule.isin([DUAL, OPPOSITE])
    assert actions.loc[vote, ["et", "xgb"]].gt(0).all().all()
    opposite = actions[actions.rule.eq(OPPOSITE)]
    on_a = actions[~actions.rule.eq(OPPOSITE)]
    assert opposite.selected.eq(opposite.b).all()
    assert on_a.selected.eq(on_a.a).all()
    err = float(full[["cash_error", "unit_error"]].max().max())
    assert err < 1e-9
    return dict(curves=len(full), action_rows=len(actions), max_account_error=err)


def replacements(data):
    records = pd.read_csv(data / "SCELTE_B.csv", parse_dates=["date", "known", "maturity"])
    assert records.known.lt(records.date).all() and records.date.lt(records.maturity).all()
    assert not records.duplicated(["market", "date"]).any()
    cohorts = []
    differences = []
    for market, raw in records.groupby("market"):
        group = raw.loc[raw.covered.gt(0)].copy()
        chosen = group[group.consensus.notna()].copy()
        assert chosen.consensus_edge.notna().all() and group.native_edge.notna().all()
        group["policy"] = group.consensus_edge.fillna(0.)
        pairs = {
            "U44_TUTTE_DATE_COPERTE": group.policy,
            "NATIVO_TUTTE_DATE_COPERTE": group.policy - group.native_edge,
            "U44_SOLO_CAMBI": chosen.consensus_edge,
            "NATIVO_STESSE_DATE": chosen.consensus_edge - chosen.native_edge,
            "MEDIA_ROSA_STESSE_DATE": chosen.consensus_edge - chosen.placebo_edge,
        }
        for label, values in pairs.items():
            dates = group.loc[values.index, "date"]
            differences.extend(dict(market=market, comparison=label, date=day, value=v)
                               for day, v in zip(dates, values))
            best = values[values.gt(0)].nlargest(3)
            cohorts.append(dict(market=market, comparison=label, total=len(raw), covered=len(group),
                                moved=len(chosen), distinct_vs_native=int(chosen.consensus.ne(chosen.native).sum()),
                                n=len(values), avg=values.mean(), without_top3=values.drop(best.index).mean(),
                                positive=float(values.gt(0).mean()), harm=float(values.lt(-.01).mean())))
    pd.DataFrame(cohorts).to_csv(data / "SINTESI_B.csv", index=False)
    delta = pd.DataFrame(differences)
    delta["month"] = delta.date.dt.to_period("M")
    panel = delta.pivot_table(index="month", columns=["market", "comparison"], values="value").reindex(
        pd.period_range("2020-01", "2026-06", freq="M"))
    panel = panel.loc[:, panel.count().ge(6)]
    pd.DataFrame(block_interval(panel, 1.), columns=["market", "comparison", *INTERVALS]).to_csv(
        data / "INTERVALLI_B.csv", index=False)
    return dict(candidate_states=len(records), quoted_markets=sorted(records.market.unique()),
                covered_states=int(records.covered.gt(0).sum()), proposals=int(records.consensus.notna().sum()))


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--output", type=Path, default=OUT)
    opts = args.parse_args()
    root = opts.output
    checksum = json.loads((root / "QA_CONTI.json").read_text())
    assert checksum["status"] == "PASS" and checksum["reference_parity"] == 12
    facts = curves(root) | replacements(root)
    (root / "QA_FINALE.json").write_text(json.dumps(checksum | facts, indent=2) + "\n")
    print(facts)


if __name__ == "__main__":
    main()
