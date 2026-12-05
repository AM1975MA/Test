"""One-sided relative phase and a trailing, family-excluded peer basket."""
from functools import lru_cache

import numpy as np

PERIODS = (10, 21, 42)
PAIRS = ("prezzo_vol", "prezzi_affini", "vol_affini")


def rms(returns):
    return np.maximum(.002, np.sqrt(np.mean(returns**2, axis=0)))


@lru_cache(maxsize=None)
def harmonic_weights(period):
    # Oldest to newest; time zero is today's close.
    t = np.arange(1 - 2*period, 1, dtype=float)
    trend = np.column_stack([np.ones(len(t)), t / len(t)])
    q, _ = np.linalg.qr(trend)
    angle = t * (2*np.pi / period)
    wave = np.column_stack([np.cos(angle), -np.sin(angle)])
    residual_wave = wave - q @ (q.T @ wave)
    return q, residual_wave, np.linalg.pinv(residual_wave)


def oscillator(values, period):
    """Complex phasor with modulus sqrt(partial R²); missing windows stay missing."""
    q, wave, weights = harmonic_weights(period)
    valid = np.isfinite(values).all(axis=0)
    x = np.where(valid[None, :], values, 0)
    x = x - x[-1]
    residual = x - q @ (q.T @ x)
    coef = weights @ residual
    length = np.hypot(*coef)
    power = np.sum(residual**2, axis=0)
    fit_power = np.sum((wave @ coef)**2, axis=0)
    out = np.zeros(len(length), complex)
    good = (power > 1e-16) & (length > 1e-12)
    out[good] = (coef[0, good]+1j*coef[1, good]) / length[good] * np.sqrt(np.clip(fit_power[good]/power[good], 0, 1))
    out[~valid] = np.nan
    return out


class Signals:
    def __init__(self, history):
        self.history = history
        self.ret = np.diff(history.log, axis=0, prepend=np.nan)
        self.logvol = np.full_like(self.ret, np.nan)
        # Each of the five terms ends on or before its row.
        sum_sq = sum(self.ret[k:k+len(self.ret)-4]**2 for k in range(5))
        self.logvol[4:] = np.log(np.maximum(.002, np.sqrt(sum_sq/5)))
        self.last_month = None
        self.neighbours = None

    def update_peers(self, t):
        hist = self.history
        month = hist.dates[t].to_period("M")
        if month == self.last_month:
            return
        self.last_month = month
        self.neighbours = np.full((len(hist.tickers), 5), -1, dtype=int)
        end = t - 85
        if end < 126:
            return
        candidates = hist.observe(end)[3]
        returns = self.ret[end-125:end+1, :]
        centered = returns - returns.mean(axis=0)
        norm = np.sqrt(np.sum(centered**2, axis=0))
        valid = np.isfinite(norm) & (norm > 1e-10)
        candidates = candidates[valid[candidates]]
        if len(candidates) < 3:
            return
        ids = np.flatnonzero(valid)
        centered = centered[:, ids] / norm[ids]
        correlations = centered.T @ centered[:, np.searchsorted(ids, candidates)]
        correlations[hist.family[ids, None] == hist.family[candidates]] = -np.inf
        # Stable order on ties follows the archived ticker order.
        best = np.argsort(-correlations, axis=1, kind="stable")[:, :min(5, len(candidates))]
        positive = np.take_along_axis(correlations, best, axis=1) > 0
        self.neighbours[ids, :best.shape[1]] = np.where(positive, candidates[best], -1)
        row, col = np.where(self.neighbours >= 0)
        assert np.all(hist.family[row] != hist.family[self.neighbours[row, col]])
        assert len(np.unique(hist.family[candidates])) == len(candidates)

    def peers(self, phasors):
        peers = self.neighbours
        z = phasors[np.maximum(peers, 0)]
        usable = (peers >= 0) & np.isfinite(z)
        count = usable.sum(axis=1)
        return np.where(count >= 3, np.where(usable, z, 0).sum(axis=1)/np.maximum(count, 1), np.nan)

    def phase(self, t, periods, oriented=False):
        self.update_peers(t)
        values = {}
        for p in set(periods.values()):
            if t < 2*p-1:
                missing = np.full(self.ret.shape[1], np.nan, dtype=complex)
                price, vol = missing, missing
            else:
                window = slice(t-2*p+1, t+1)
                price = oscillator(self.history.log[window], p)
                vol = oscillator(self.logvol[window], p)
            for pair, period in periods.items():
                if p != period:
                    continue
                target, source = {"prezzo_vol": (price, vol), "prezzi_affini": (price, None),
                                  "vol_affini": (vol, None)}[pair.split(".")[0]]
                source = self.peers(target) if source is None else source
                values[pair] = source * np.conj(target)
                if oriented and pair == "prezzi_affini":
                    values["orientati"] = np.column_stack([target.real, target.imag, source.real, source.imag])
        return values


def selftest():
    for period in PERIODS:
        t = np.arange(1-2*period, 1)
        for delay in (-2, 0, 2):
            angle = 2*np.pi/period
            x = np.cos(angle*t + .4) + .13*t + 1
            y = np.cos(angle*(t+delay) + .4) - .07*t - 3
            a, b = oscillator(np.column_stack([x, y]), period)
            measured = np.angle(b*np.conj(a))/angle
            np.testing.assert_allclose(measured, delay, atol=1e-10)
    x = np.full((20, 2), 3.)
    x[0, 0] = np.nan
    assert np.isnan(oscillator(x, 10)[0]) and oscillator(x, 10)[1] == 0


if __name__ == "__main__":
    selftest()
