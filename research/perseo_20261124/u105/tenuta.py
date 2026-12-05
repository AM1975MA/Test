"""Measure the first pullback after a volatility-scaled rebound using past closes."""
import argparse
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "u103"))
from riaddestra import END, PREFIX, History, local_data, rank, winners


def track(prices, sessions, scale):
    """One ticker, in observation order. Thresholds for an episode freeze at its initial fall."""
    ready, falling, rising, pulling = range(4)
    state = ready
    peak = prices[0]
    trough = rebound = correction = unit = np.nan
    last_pull = -100
    value = np.nan
    observed = np.full(len(prices), np.nan)
    for i, price in enumerate(prices):
        if i and sessions[i] - sessions[i - 1] > 5:
            state, peak, value = ready, price, np.nan
        if not np.isfinite(scale[i]):
            state, peak, value = ready, price, np.nan
            continue
        if state == ready:
            peak = max(peak, price)
            if peak - price >= 2 * scale[i]:
                state, trough, unit = falling, price, scale[i]
        elif state == falling:
            trough = min(trough, price)
            if price - trough >= 2 * unit:
                state, rebound, value = rising, price, np.nan
        elif state == rising:
            rebound = max(rebound, price)
            if rebound - price >= unit:
                state, correction, last_pull = pulling, price, sessions[i]
        else:
            correction = min(correction, price)
            if price - correction >= unit:
                state, peak = ready, price
        if state == pulling:
            # Convert log-price differences to the retained share of the price gain.
            value = np.expm1(correction - trough) / np.expm1(rebound - trough)
        if sessions[i] - last_pull < 21:
            observed[i] = value
    return observed


def trajectory(hist):
    result = np.full(hist.log.shape, np.nan)
    for j in range(len(hist.tickers)):
        ix = np.flatnonzero(np.isfinite(hist.log[:, j]))
        if len(ix) < 65:
            continue
        series = pd.Series(hist.log[ix, j])
        # At a break, restart the volatility history too.
        segment = np.cumsum(np.diff(ix, prepend=ix[0]) > 5)
        sigma = series.groupby(segment).transform(
            lambda s: s.diff().rolling(63).std(ddof=1).shift(1)).clip(lower=.002)
        result[ix, j] = track(series.to_numpy(), ix, sigma.to_numpy())
    return result


def selftest():
    prices = np.array([110, 108, 100, 103, 110, 108, 107, 108.5, 110, 107, 102, 106])
    x = np.log(prices)
    ix = np.arange(len(x))
    value = track(x, ix, np.full(len(x), .01))
    assert np.isnan(value[:5]).all()
    np.testing.assert_allclose(value[5:9], [.8, .7, .7, .7])
    assert np.isnan(value[-1])
    for stop in range(1, len(ix)):
        np.testing.assert_array_equal(value[:stop], track(x[:stop], ix[:stop], np.full(stop, .01)))
    failed = np.log([110, 107, 100, 104, 110, 108, 98])
    assert track(failed, np.arange(len(failed)), np.full(len(failed), .01))[-1] < 0


def strata_for(x):
    def tercile(v):
        return np.minimum(2, np.floor((rank(v) + .5) * 3)).astype(int)
    return 3 * tercile(x[:, -1]) + tercile(x[:, 1:4].mean(axis=1))


def contrast(strata, metric, y, selected):
    high, low = winners(y), winners(-y)
    parts = []
    for cell in np.unique(strata):
        same = (strata == cell) & np.isfinite(metric) & selected
        if same.sum() < 3:
            continue
        pct = rank(metric[same]) + .5
        a, b = pct >= 2/3, pct <= 1/3
        known = np.isfinite(y[same])
        a, b = a & known, b & known
        n = min(a.sum(), b.sum())
        if n:
            parts.append([n, *(z[same][a].mean()-z[same][b].mean() for z in [high, low, y])])
    if not parts:
        return [0, np.nan, np.nan, np.nan]
    parts = np.array(parts)
    return [int(parts[:, 0].sum()), *np.average(parts[:, 1:], weights=parts[:, 0], axis=0)]


def diagnostic(m, cache, out):
    hist = History(m, cache, END)
    measured = trajectory(hist)
    files = sorted((PROJECT / "u103/risultati").glob(f"punteggi_{m}_*.csv.gz"))
    roster = pd.concat([pd.read_csv(f, parse_dates=["origine", "fine"]) for f in files], ignore_index=True)
    records = []
    for day, g in roster[roster.fine.notna()].groupby("origine"):
        t = hist.dates.get_loc(day) - 1
        ids = hist.tickers.get_indexer(g.ticker)
        assert ids.min() >= 0 and hist.dates[t] < day
        values = measured[t, ids]
        features, _, _ = local_data(hist, t, ids, np.zeros(len(ids)))
        strata = strata_for(features["neutra"])
        all_etfs = np.ones(len(g), dtype=bool)
        for group, mask in [("paniere", all_etfs), ("scelti_U103", g.scelto_U103.eq(1).to_numpy())]:
            n, hi, lo, profit = contrast(strata, values, g.esito.to_numpy(), mask)
            records.append(dict(origine=day, gruppo=group, candidati=int(mask.sum()),
                                misurabili=np.isfinite(values[mask]).sum(), coppie_equivalenti=n,
                                delta_top=hi, delta_bottom=lo, delta_lordo=profit))
    k = hist.dates.searchsorted(PREFIX, side="right")
    short = History(m, cache, PREFIX)
    np.testing.assert_array_equal(measured[:k], trajectory(short))
    pd.DataFrame(records).to_csv(out/f"diagnosi_mesi_{m}.csv", index=False, float_format="%.12g")


def synth(out):
    rows = []
    for m in ["USA", "EU", "TR"]:
        d = pd.read_csv(out/f"diagnosi_mesi_{m}.csv", parse_dates=["origine"])
        for group, g in d.groupby("gruppo"):
            for name, f in [("2020_2023", g[g.origine.dt.year<=2023]),
                            ("2024_2026", g[g.origine.dt.year>=2024]), ("intero", g)]:
                fields = ["delta_top", "delta_bottom", "delta_lordo"]
                n = len(f)
                rng = np.random.default_rng(105)
                starts = rng.integers(0, n, size=(10000, (n + 2)//3, 1))
                blocks = ((starts + np.arange(3)) % n).reshape(10000, -1)[:, :n]
                means = np.nanmean(f[fields].to_numpy()[blocks], axis=1)
                quantiles = np.nanquantile(means, [.025,.975], axis=0)
                bounds = {col+suffix: val for suffix, vals in zip(["_inf95", "_sup95"], quantiles)
                          for col, val in zip(fields, vals)}
                rows.append(dict(mercato=m, gruppo=group, periodo=name, mesi=len(f),
                                 mesi_confrontabili=f.delta_top.count(),
                                 copertura=f.misurabili.sum()/f.candidati.sum(),
                                 coppie_equivalenti=f.coppie_equivalenti.sum(),
                                 **f[fields].mean().to_dict(), **bounds))
    pd.DataFrame(rows).to_csv(out/"diagnosi.csv", index=False, float_format="%.12g")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("market", choices=["USA","EU","TR","sintesi"])
    p.add_argument("cache", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    selftest()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        if a.market == "sintesi":
            synth(a.out)
        else:
            diagnostic(a.market, a.cache, a.out)
