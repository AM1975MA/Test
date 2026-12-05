"""Reconcile U99, remove local drift, and retain the U98 path forecast at monthly origins."""
from collections import deque
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path[:0] = [str(PROJECT/"u98"), str(PROJECT/"u94")]
from dati import H, History
from traiettorie import Fit
from panel import calendar

FLOOR = .002


def dispersion(r, allow_missing=False):
    """Match population moments before applying the common daily floor."""
    avg = np.nanmean if allow_missing else np.mean
    mu = avg(r, axis=0)
    var = avg((r-mu)**2, axis=0)
    raw = np.sqrt(avg(r*r, axis=0))
    clean = np.sqrt(var)
    same = np.isfinite(raw)
    np.testing.assert_allclose(raw[same]**2, (var+mu**2)[same], rtol=2e-12, atol=1e-16)
    return np.maximum(raw, FLOOR), np.maximum(clean, FLOOR)


class VolFit:
    def __init__(self, n):
        self.stats = np.zeros((5, n))

    def add(self, x, y, valid):
        j = valid & np.isfinite(x) & np.isfinite(y)
        a, b = np.clip(x[j], -4, 4), np.clip(y[j], -4, 4)
        self.stats[:, j] += np.stack([np.ones(len(a)), a, b, a*a, a*b])

    def predict(self, x):
        n, sx, sy, xx, xy = self.stats
        mean = sx/np.maximum(n, 1)
        slope = (xy-mean*sy)/(xx-mean*sx+24)
        return np.where(n >= 24, sy/(n+24)+(x.clip(-4, 4)-mean)*slope, 0)


def weekly(hist, market, out):
    r = np.diff(hist.log, axis=0, prepend=np.nan)
    sessions = calendar(market, hist.dates)
    prev = {hist.dates.get_loc(day)-1: day for day in sessions if day>hist.dates[0]}
    weekly_ids = set(hist.weeks)
    n = len(hist.tickers)
    local = Fit(n, np.inf, False)
    volfit = [VolFit(n), VolFit(n)]
    queue = deque()
    monthly, scores, bias = {}, [], []
    for t in sorted(weekly_ids.union(prev)):
        if t < 63:
            continue
        while queue and queue[0][0]+H < t:
            j, ok, scale, recent, x = queue.popleft()
            future = hist.future(j, scale)
            local.add(np.empty((n, 0)), future, ok)
            realized = dispersion(r[j+1:j+1+H])
            for i, model in enumerate(volfit):
                model.add(x[i], np.log(realized[i]/recent[i]), ok & np.isfinite(future).all(axis=1))
        if t in prev:
            # Convert the U98 21-session conditional expected log return back to price units.
            past = hist.log[t-63:t+1]
            scale = np.maximum(.002, np.std(np.diff(past, axis=0), axis=0, ddof=1))
            monthly[prev[t]] = local.base(np.arange(n))[:, -1]*scale*np.sqrt(H)
        if t not in weekly_ids:
            continue
        ok, scale, _, ids = hist.observe(t)
        recent, slow = dispersion(r[t-20:t+1]), dispersion(r[t-62:t+1])
        x = [np.log(a/b) for a,b in zip(recent, slow)]
        queue.append((t, ok, scale, recent, x))
        if hist.dates[t].year < 2020 or t+H>=len(r):
            continue
        realized = dispersion(r[t+1:t+H+1])
        js = ids[np.isfinite(realized[1][ids])]
        if not len(js):
            continue
        row = dict(origine=hist.dates[t], fine=hist.dates[t+H], n=len(js))
        for i, name in enumerate(["rms", "centrata"]):
            preds = {"persistenza":recent[i], "miscela":np.sqrt(recent[i]*slow[i]),
                     "appresa":recent[i]*np.exp(volfit[i].predict(x[i]))}
            for rule, f in preds.items():
                row[name+"_"+rule] = np.mean(abs(np.log(f[js]/realized[1][js])))
                if i == 0:
                    row["u99_"+rule] = np.mean(abs(np.log(f[js]/realized[0][js])))
        scores.append(row)
        # Inflation in information available at origin, independent of future outcome coverage.
        momentum = hist.log[t,ids]-hist.log[t-63,ids]
        pct = pd.Series(momentum).rank(pct=True).to_numpy()
        for label, valid in [("basso",pct<=.2),("medio",(pct>.4)&(pct<=.6)),("alto",pct>.8)]:
            k = ids[valid]
            if len(k):
                bias.append((hist.dates[t], label, len(k), np.mean(recent[0][k]/recent[1][k]-1),
                             np.mean(slow[0][k]/slow[1][k]-1)))
    pd.DataFrame(scores).to_csv(out/"rischio.csv.gz", index=False, float_format="%.12g")
    pd.DataFrame(bias, columns="origine gruppo n eccesso21 eccesso63".split()).to_csv(out/"bias.csv.gz", index=False, float_format="%.12g")
    return monthly


def selftest():
    e = np.random.default_rng(42).normal(0,.01,(63,12))
    _, before = dispersion(e)
    _, after = dispersion(e+np.linspace(-.025,.025,12))
    np.testing.assert_allclose(before,after,atol=1e-14)
    constant = np.full((63,3), .01)
    raw, clean = dispersion(constant)
    assert np.all(clean == FLOOR) and np.all(raw>clean)


if __name__ == "__main__":
    selftest()
