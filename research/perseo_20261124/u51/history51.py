"""Predict monthly relative outcomes from past states of each ETF and its peers."""

from dataclasses import dataclass, replace

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from universe import monthly, prepare


NATIVE = "NATIVO"
CLUSTER = "STORIA_CLUSTER"
TICKER = "STORIA_TICKER"
RULES = (NATIVE, CLUSTER, TICKER)


@dataclass(frozen=True)
class History:
    start: int
    maturity: int
    state: np.ndarray
    relative: np.ndarray


class ConditionedHistory:
    def __init__(self, raw):
        self.raw = raw
        factors = prepare(raw)
        self.reference = factors.broad_open
        self.frames = {f.day: f for f in factors.frames}
        self.ends = dict(zip(monthly(raw.dates)[:-1], monthly(raw.dates)[1:]))
        self.history = []
        for k, end in self.ends.items():
            if k not in self.frames:
                continue
            frame = self.frames[k]
            rel = self.outcome(k, end)
            if np.isfinite(rel[frame.asset]).sum() < 8:
                continue
            state = np.full((len(raw.names), 3), np.nan)
            state[frame.asset] = frame.x[:, [0, 1, 5]]
            self.history.append(History(k, end, state, rel.clip(-.35, .35)))

    def outcome(self, k, end):
        change = np.log(self.raw.open[end] / self.raw.open[k])
        return change - np.log(self.reference[end] / self.reference[k])

    def predict(self, k, ids):
        recent = [event for event in self.history if event.maturity < k][-48:]
        if len(recent) < 24 or k not in self.frames:
            return None
        past = np.stack([event.state for event in recent])
        labels = np.stack([event.relative for event in recent])
        known = np.isfinite(labels) & np.isfinite(past).all(axis=2)
        train = np.where(known, labels, 0.)
        frame = self.frames[k]
        address = {int(j): i for i, j in enumerate(frame.asset)}
        rows = []
        for j in ids:
            i = address[j]
            peers = frame.asset[(frame.cluster == frame.cluster[i]) & (frame.asset != j)]
            compared = np.r_[j, peers]
            x = frame.x[i, [0, 1, 5]]
            available = known[:, compared]
            distances = np.mean(np.square(past[:, compared]-x), axis=2)
            support = np.where(available, np.exp(-.5 * distances), 0.)
            y = train[:, compared]
            observed = available[:, 1:].sum(axis=1).clip(min=1)
            peer_weight = support[:, 1:] / observed[:, None]
            pooled = float(np.sum(peer_weight * y[:, 1:]) / (8. + peer_weight.sum()))
            own = support[:, 0]
            estimate = float((8. * pooled + own @ y[:, 0]) / (8. + own.sum()))
            rows.append((pooled, estimate, int(available[:, 0].sum()), float(own.sum()),
                         len(peers), float(peer_weight.sum())))
        stamp = self.raw.dates[recent[-1].maturity]
        assert stamp < self.raw.dates[k]
        return np.asarray(rows), len(recent), stamp


def percentile(x):
    return (rankdata(x)-1.) / (len(x)-1.)


def scores(native, estimates):
    prior = percentile(native)
    return {NATIVE: prior, CLUSTER: .75 * prior + .25 * percentile(estimates[:, 0]),
            TICKER: .75 * prior + .25 * percentile(estimates[:, 1])}


def order(values):
    return np.argsort(-values, kind="stable")


def causal_audit(full):
    raw = full.raw
    date = pd.Timestamp("2024-07-01")
    k = min(v for v in full.frames if raw.dates[v] >= date)
    perm = np.random.default_rng(510).permutation(len(raw.names))
    find = np.argsort(perm)
    op, cl = raw.open[:k+1, perm].copy(), raw.close[:k+1, perm].copy()
    op[-1] *= .81
    cl[-1] *= 1.17
    renamed = np.array([f"audit_{j}" for j in range(len(perm))])
    altered = replace(raw, dates=raw.dates[:k+1], names=renamed, open=op, close=cl)
    prefix = ConditionedHistory(altered)
    a = full.frames[k]
    b = prefix.frames[k]
    np.testing.assert_array_equal(a.asset, perm[b.asset])
    np.testing.assert_array_equal(a.cluster, b.cluster)
    np.testing.assert_allclose(a.x, b.x, rtol=0., atol=1e-11)
    ordinary, count, stamp = full.predict(k, a.asset)
    changed, other_count, other_stamp = prefix.predict(k, find[a.asset])
    np.testing.assert_allclose(ordinary, changed, rtol=0., atol=1e-11)
    assert count == other_count and stamp == other_stamp
    return dict(date=raw.dates[k], last_maturity=stamp, forecasts=len(ordinary), fit_months=count)
