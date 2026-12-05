"""Reconstruct the original individual score before the first archived year."""
import argparse
from collections import deque
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd


def prehistory(project, cache, out, market):
    sys.path.insert(0, str(project / "u100"))
    from rischio import History, weekly
    from panel import frame
    from gruppi import Ridge, local_data, rank

    out.mkdir(exist_ok=True, parents=True)
    hist = History(market, cache, "2020-02-05")
    # Keep upstream monthly and weekly fits identical to U100, including their warm-up.
    weekly_state = weekly(hist, market, out)
    roster = frame(market, cache, hist.dates[-1])
    fit = Ridge(5)
    queue = deque()
    scores = []
    for day, g in roster.groupby("date", sort=True):
        while queue and queue[0][0] < day:
            _, x, returns = queue.popleft()
            if np.isfinite(returns).sum() >= 8:
                target = rank(returns)
                target[~np.isfinite(returns)] = np.nan
                fit.add(x, target, np.ones(len(x)))
        t = hist.dates.get_loc(day) - 1
        ids = hist.tickers.get_indexer(g.ticker)
        assert ids.min() >= 0 and g.family.is_unique and (g.known < day).all()
        features, momentum, _ = local_data(hist, t, ids, weekly_state[day][ids])
        fallback = np.mean(np.column_stack([rank(m) for m in momentum.T]), axis=1)
        values = fit.predict(features["neutra"], fallback)
        end = g.end.iloc[0]
        if pd.notna(end):
            queue.append((end, features["neutra"], g.ret.to_numpy()))
        if day >= pd.Timestamp("2015-01-01"):
            scores.append(pd.DataFrame(dict(origine=day, fine=end, ticker=g.ticker, cluster=g.cluster,
                                            esito=g.ret, neutra=values)))
    data = pd.concat(scores, ignore_index=True)
    original = pd.read_csv(project / "u100/risultati" / f"punteggi_{market}_2020.csv.gz",
                           parse_dates=["origine", "fine"])
    a = data[data.origine.dt.year == 2020].sort_values(["origine", "ticker"])
    b = original[original.origine.isin(a.origine)].sort_values(["origine", "ticker"])
    assert len(a) > 0
    for col in ["origine", "ticker", "cluster"]:
        np.testing.assert_array_equal(a[col], b[col])
    np.testing.assert_allclose(a.neutra, b.neutra, rtol=2e-11, atol=1e-13)
    data[data.origine.dt.year < 2020].to_csv(out/"pre2020.csv.gz", index=False, float_format="%.12g")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for arg in ["project", "cache", "out"]:
        p.add_argument(arg, type=Path)
    p.add_argument("market", choices=["EU", "USA", "TR"])
    args = p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        prehistory(args.project, args.cache, args.out, args.market)
