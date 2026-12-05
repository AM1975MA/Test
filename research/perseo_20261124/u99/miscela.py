"""Fit the one common geometric blend on development data only."""
from pathlib import Path
import argparse
import json
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"u98"))
from dati import H, History
from segnali import rms


def select(cache, out):
    weights = np.arange(5)/4
    rows = []
    for market in ("EU", "USA", "TR"):
        hist = History(market, cache, "2023-12-31")
        ret = np.diff(hist.log, axis=0, prepend=np.nan)
        for t in hist.weeks:
            if t < 63 or hist.dates[t].year < 2020 or t+H >= len(ret):
                continue
            ids = hist.observe(t)[3]
            y = rms(ret[t+1:t+H+1])[ids]
            a, b = rms(ret[t-20:t+1])[ids], rms(ret[t-62:t+1])[ids]
            valid = np.isfinite(y)
            if valid.any():
                for w in weights:
                    error = np.abs(np.log(y[valid]/a[valid])-w*np.log(b[valid]/a[valid]))
                    rows.append((market, hist.dates[t], w, error.mean()))
    data = pd.DataFrame(rows, columns=["mercato", "origine", "peso63", "errore_vol"])
    table = data.groupby(["mercato", "peso63"]).errore_vol.mean().reset_index()
    # Relative loss so that all three baskets receive equal weight independently of difficulty.
    table["relativo"] = table.errore_vol/table.groupby("mercato").errore_vol.transform("first")
    w = table.groupby("peso63").relativo.mean().idxmin()
    lock = out/"scelte.json"
    values = json.loads(lock.read_text())
    values["peso63"] = float(w)
    lock.write_text(json.dumps(values, indent=2)+"\n")
    table.to_csv(out/"sviluppo_miscela.csv", index=False)


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("out", type=Path)
    a=p.parse_args()
    select(a.cache, a.out)
