"""Verify account summaries and measure paired uncertainty against matched controls."""

import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "u57"))
from analyze57 import block_interval, INTERVALS

KEY = ["market", "bps", "lag", "slip", "confirm"]
KEEP = "U44"
PROTECTION = "AMPIEZZA"
CONSTANT = "QUOTA_COSTANTE"
EVENT = "CAMBIO_LEADERSHIP"
FIXED = "CALENDARIO_STESSI_MESI"
ALL = "CALENDARIO_TUTTI"


def differences(opening, pairs, output):
    wide = opening.assign(month=opening.date.dt.to_period("M")).pivot(
        index="month", columns=KEY + ["rule"], values="nav")
    changes = np.log(wide).diff().iloc[1:]
    assert changes.notna().all().all() and len(changes) == 78
    records, edges = [], []
    years = (opening.date.max() - opening.date.min()).days / 365.2425
    for trial, comparator in pairs:
        base = changes.xs(comparator, level="rule", axis=1)
        delta = changes.xs(trial, level="rule", axis=1) - base
        for key, edge in delta.items():
            index = (*key, trial, comparator)
            top = edge[edge.gt(0)].nlargest(3)
            start = base[key].sum()
            effect = np.expm1((start + edge.sum() - top.sum()) / years) - np.expm1(start / years)
            records.append((*index, effect, "|".join(str(x) for x in top.index)))
        delta.columns = pd.MultiIndex.from_tuples([(*k, trial, comparator) for k in delta.columns])
        edges.append(delta)
    keys = KEY + ["rule", "comparator"]
    ci = pd.DataFrame(block_interval(pd.concat(edges, axis=1), 12.), columns=keys + INTERVALS)
    sensitive = pd.DataFrame(records, columns=keys + ["delta_cagr_without_top3", "omitted"])
    ci.merge(sensitive, validate="one_to_one").to_csv(output, index=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--protection", type=Path, required=True)
    parser.add_argument("--weekly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    opt = parser.parse_args()
    opt.output.mkdir(parents=True, exist_ok=True)
    for name, summary, book, period in (
        ("PROTEZIONE", opt.protection / "CONTI.csv", opt.protection / "NAV.csv", "INTERO"),
        ("SETTIMANALE", opt.weekly / "CONTI_SETTIMANALI.csv", None, None),
    ):
        report = pd.read_csv(summary, float_precision="round_trip")
        if period is None:
            monthly = pd.read_csv(opt.weekly / "NAV_SETTIMANALI.csv", parse_dates=["month"],
                                  float_precision="round_trip").rename(columns={"month": "date"})
            expected = report.set_index(KEY + ["rule"]).cagr
            for key, g in monthly.groupby(KEY + ["rule"]):
                cagr = np.expm1(np.log(g.nav.iloc[-1] / g.nav.iloc[0]) * 365.2425 /
                                (g.date.iloc[-1] - g.date.iloc[0]).days)
                assert abs(cagr - expected[key]) <= 1e-13
            differences(monthly, [(EVENT, KEEP), (EVENT, FIXED), (ALL, KEEP)],
                        opt.output / f"INCERTEZZA_{name}.csv")
            continue
        path = pd.read_csv(book, parse_dates=["date"], float_precision="round_trip")
        full = report.query('period == "INTERO"').set_index(["sample", *KEY, "rule"])
        assert len(full) == 48
        for key, group in path.groupby(["sample", *KEY, "rule"]):
            nav = group.nav
            np.testing.assert_allclose([nav.iloc[-1] - 1, (nav / nav.cummax() - 1).min()],
                                       full.loc[key, ["ret", "maxdd"]].to_numpy(float), atol=1e-13, rtol=0.)
        hist = path.query('sample == "STORICO"').copy()
        month = hist.date.dt.to_period("M")
        monthly = hist.assign(month=month).groupby(KEY + ["rule", "month"], as_index=False).first()
        differences(monthly, [(PROTECTION, KEEP), (PROTECTION, CONSTANT)],
                    opt.output / f"INCERTEZZA_{name}.csv")


if __name__ == "__main__":
    main()
