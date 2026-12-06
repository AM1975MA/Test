"""Applica le due condizioni preregistrate ai piani nativi e verifica il prefisso."""
import argparse
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = Path(os.environ.get("PERSEO_RESEARCH", HERE.parent)).resolve()
PARENT = PROJECT / "spettro_momenti" / "risultati"
OUT = HERE / "risultati"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(PROJECT / "spettro_momenti"))
from common import WORK, load_csv, save, state
from conferma import run


def momentum(close, dates, assets, known, old, candidate):
    if old == candidate:
        return np.nan
    i = dates.get_loc(known)
    cols = assets.get_indexer([candidate, old])
    if i < 63 or min(cols) < 0:
        return np.nan
    prices = close[np.ix_([i-63, i], cols)]
    if not (np.isfinite(prices) & (prices > 0)).all():
        return np.nan
    returns = np.log(prices[1] / prices[0])
    return returns[0] - returns[1]


def builder(name, span, base, out):
    src = load_csv(PARENT / f"scelte_{name}_{span}.csv.gz")
    with np.load(WORK / "corrette" / f"{name}.npz") as data:
        dates = pd.DatetimeIndex(data["dates"])
        n = dates.searchsorted(base.days[-1], side="right")
        dates, close = dates[:n], data["close"][:n]
        assets = pd.Index(data["names"])
    cols = ["date", "known", "old", "rule", "chosen"]
    selections = src[cols].drop_duplicates().pivot(index=cols[:3], columns="rule", values="chosen")
    selections = selections.reset_index().sort_values("date")
    plans = {k:base.plans.copy() for k in ("FORZA63","DIREZIONE63","ACCORDO")}
    signals, diagnostics = [], []
    for r in selections.itertuples():
        assert r.known < r.date and r.known in dates
        slot = "a" if base.plans.at[r.date,"a"] == r.old else "b"
        assert base.plans.at[r.date,slot] == r.old
        mc = momentum(close, dates, assets, r.known, r.old, r.COMBINATO)
        md = momentum(close, dates, assets, r.known, r.old, r.DIREZIONE)
        choices = dict(FORZA63=r.COMBINATO if mc > 0 else r.old,
                       DIREZIONE63=r.DIREZIONE if md > 0 else r.old,
                       ACCORDO=r.COMBINATO if r.COMBINATO == r.DIREZIONE else r.old)
        for rule, ticker in choices.items():
            plans[rule].at[r.date,slot] = ticker
        signals.append(dict(origin=r.date,date=r.date,known=r.known,old=r.old,
                            COMBINATO=r.COMBINATO,DIREZIONE=r.DIREZIONE,**choices,
                            forza_combinato=mc,forza_direzione=md))
        j = base.plans.index.get_loc(r.date) + 1
        if j < len(base.plans):
            diagnostics.append(dict(origin=r.date, end=base.plans.index[j]))
    return plans, pd.DataFrame(signals), pd.DataFrame(diagnostics)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("market", choices=["USA","EU","TR"])
    a.add_argument("inputs", type=Path)
    opt = a.parse_args()
    run(opt.market, opt.inputs, OUT, builder, "condizioni")
    print(opt.market, "conti e prefisso verificati", flush=True)
