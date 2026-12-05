"""Causal multi-output regression and nested tests of volatility and relative phase."""
from collections import deque
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "u98"))
from dati import H, History
from traiettorie import Fit, metrics
from segnali import PAIRS, PERIODS, Signals, rms

Q = H + 1


class Regression:
    def __init__(self, n, k):
        self.n = np.zeros(n, dtype=int)
        self.x = np.zeros((n, k))
        self.y = np.zeros((n, Q))
        self.xx = np.zeros((n, k, k))
        self.xy = np.zeros((n, k, Q))

    def add(self, x, y, ok):
        ids = np.flatnonzero(ok & np.isfinite(x).all(axis=1) & np.isfinite(y).all(axis=1))
        a, b = x[ids], y[ids].clip(-4, 4)
        self.n[ids] += 1
        self.x[ids] += a
        self.y[ids] += b
        self.xx[ids] += a[:, :, None] * a[:, None, :]
        self.xy[ids] += a[:, :, None] * b[:, None, :]

    def corrections(self, x, ids, dimensions):
        output = [np.zeros((len(ids), Q)) for _ in dimensions]
        active = (self.n[ids] >= 24) & np.isfinite(x[ids]).all(axis=1)
        j = ids[active]
        if not len(j):
            return output, active
        mean = self.x[j] / self.n[j, None]
        gram = self.xx[j] - self.x[j, :, None] * mean[:, None, :]
        cross = self.xy[j] - mean[:, :, None] * self.y[j, None, :]
        current = x[j] - mean
        for result, k in zip(output, dimensions):
            beta = np.linalg.solve(gram[:, :k, :k] + 24*np.eye(k), cross[:, :k])
            result[active] = (current[:, None, :k] @ beta)[:, 0]
        return output, active


def run(market, cache, out, stage, end, lock):
    hist = History(market, cache, end)
    signals = Signals(hist)
    n = len(hist.tickers)
    periods = {}
    if stage == "periodi":
        periods = {f"{pair}.{p}": p for pair in PAIRS for p in PERIODS}
    if stage == "conferma":
        periods = lock["periodi"]
    lags = (5, 21) if stage == "vol" else (lock["lag_vol"],)
    local = Fit(n, np.inf, False)
    vol_sum = np.zeros(n)
    models = {k: Regression(n, 1) for k in lags}
    phases = {pair: Regression(n, 3) for pair in periods}
    oriented = Regression(n, 5) if stage == "conferma" else None
    queue = deque()
    scores, hashes, examples, events = [], [], [], []
    ticker_scores = {}
    for t in hist.weeks:
        if t < 63:
            continue
        while queue and queue[0][0]+H < t:
            j, scale, recent, ok, vr, angles = queue.popleft()
            y = hist.future(j, scale)
            vr_target = np.log(rms(signals.ret[j+1:j+1+H])/recent)
            target = np.column_stack([y, vr_target])
            local.add(np.empty((n, 0)), y, ok)
            valid = ok & np.isfinite(target).all(axis=1)
            vol_sum[valid] += np.clip(vr_target[valid], -4, 4)
            for k, model in models.items():
                model.add(vr[k], target, ok)
            for pair, model in phases.items():
                z = angles[pair]
                model.add(np.column_stack([vr[lags[0]], z.real, z.imag]), target, ok)
            if oriented is not None:
                oriented.add(np.column_stack([vr[lags[0]], angles["orientati"]]), target, ok)
        ok, scale, _, ids = hist.observe(t)
        recent = rms(signals.ret[t-20:t+1])
        slow = rms(signals.ret[t-62:t+1])
        vr = {k: np.log(rms(signals.ret[t-k+1:t+1])/slow).clip(-4, 4)[:, None] for k in lags}
        angles = signals.phase(t, periods, oriented is not None) if periods else {}
        queue.append((t, scale, recent, ok, vr, angles))
        date = hist.dates[t]
        start = "2024-01-01" if stage == "conferma" else "2020-01-01"
        if date < pd.Timestamp(start) or not len(ids):
            continue
        base = np.column_stack([local.base(ids), np.where(local.total[ids] >= 24, vol_sum[ids]/(local.n[ids]+24), 0)])
        pred = {"storico": base}
        coverage = {"storico": local.total[ids] >= 24}
        for k, model in models.items():
            (corr,), active = model.corrections(vr[k], ids, [1])
            pred[f"vol{k}"] = base + corr
            coverage[f"vol{k}"] = active
        for pair, model in phases.items():
            z = angles[pair]
            x = np.column_stack([vr[lags[0]], z.real, z.imag])
            (v, cosine, sine), active = model.corrections(x, ids, [1, 2, 3])
            # Center both contrasts on the volatility forecast. Same pair rows for all slopes.
            for suffix, correction in [("cos", cosine), ("fase", sine)]:
                key = f"{pair}_{suffix}"
                pred[key] = pred[f"vol{lags[0]}"] + (correction - v)
                coverage[key] = active
        if oriented is not None:
            x = np.column_stack([vr[lags[0]], angles["orientati"]])
            (v, own, both), active = oriented.corrections(x, ids, [1, 3, 5])
            for key, correction in [("ciclo_proprio", own), ("ciclo_affini", both)]:
                pred[key] = pred[f"vol{lags[0]}"] + (correction - v)
                coverage[key] = active
        mix = float(lock.get("peso63", 0))*np.log(slow[ids]/recent[ids])
        if stage == "conferma":
            sha = hashlib.sha256(ids.astype("<i4").tobytes() + recent[ids].astype("<f8").tobytes())
            sha.update(mix.astype("<f8").tobytes())
            for key, f in pred.items():
                sha.update(key.encode())
                sha.update(f.astype("<f8").tobytes())
            hashes.append((date, len(ids), sha.hexdigest()))
        if t+H >= len(hist.dates):
            continue
        y_all = hist.future(t, scale)[ids]
        keep = np.isfinite(y_all).all(axis=1)
        if not keep.any():
            continue
        js, y = ids[keep], y_all[keep]
        realized = np.log(rms(signals.ret[t+1:t+H+1])[js]/recent[js])
        for key, fc in pred.items():
            f = fc[keep, :H]
            error, raw, shape, sign = metrics(f, y, scale[js])
            scores.append((date, hist.dates[t+H], key, len(js), coverage[key][keep].sum(),
                           error.mean(), raw.mean(), shape.mean(), ((1+sign[:, 2])/2).mean(),
                           np.abs(fc[keep, H]-realized).mean(), np.abs(realized).mean(), np.abs(realized-mix[keep]).mean()))
            if stage != "conferma":
                continue
            active = coverage[key][keep]
            counts = ticker_scores.setdefault(key, np.zeros((n, 6)))
            counts[js, 0] += 1
            counts[js, 1] += error.mean(axis=1)
            counts[js, 2] += np.abs(fc[keep, H]-realized)
            counts[js, 3] += active
            counts[js, 4] += active * error.mean(axis=1)
            counts[js, 5] += active * np.abs(fc[keep, H]-realized)
            # The realized shapes are scoring labels only, identical to U98.
            first, second = y[:, 9], (y[:, 20]*np.sqrt(21)-y[:, 9]*np.sqrt(10))/np.sqrt(11)
            f1, f2 = f[:, 9], f[:, 20]*np.sqrt(21)-f[:, 9]*np.sqrt(10)
            for name, a, b in [("minimo_ripresa", -1, 1), ("massimo_flessione", 1, -1)]:
                event = (a*first > .5) & (b*second > .5)
                called = (a*f1>0) & (b*f2>0)
                events.append((date, hist.dates[t+H], key, name, len(y), event.sum(), called.sum(), (event & called).sum()))
            if market == "EU" and "EXSA.DE" in hist.tickers[js]:
                j = hist.tickers[js].get_loc("EXSA.DE")
                examples.append((date, key, *(np.expm1(f[j]*scale[js[j]]*np.sqrt(np.arange(1, H+1)))), np.exp(fc[keep, H][j])*recent[js[j]], np.exp(realized[j])*recent[js[j]]))
    dest = out / market
    dest.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(scores, columns="origine fine metodo famiglie attive errore errore_rendimento forma direzione21 errore_vol persistenza_vol miscela_vol".split()).to_csv(dest/"origini.csv.gz", index=False, float_format="%.12g")
    if stage == "conferma":
        pd.DataFrame(hashes, columns=["origine", "famiglie", "sha256"]).to_csv(dest/"impronte.csv", index=False)
        pd.DataFrame(events, columns="origine fine metodo forma totale casi segnalate corrette".split()).to_csv(dest/"svolte.csv.gz", index=False)
        tables = []
        for key, counts in ticker_scores.items():
            covered = counts[:, 0] > 0
            table = pd.DataFrame(counts[covered], columns="date somma_errori somma_errori_vol attive somma_errori_attivi somma_errori_vol_attivi".split())
            table.insert(0, "metodo", key)
            table.insert(0, "famiglia", hist.family[covered])
            table.insert(0, "ticker", hist.tickers[covered])
            tables.append(table)
        if tables:
            pd.concat(tables, ignore_index=True).to_csv(dest/"ticker.csv.gz", index=False, float_format="%.12g")
        if examples:
            pd.DataFrame(examples, columns=["origine", "metodo", *[f"r{i}" for i in range(1, H+1)], "vol_prev", "vol_reale"]).to_csv(dest/"EXSA.csv.gz", index=False, float_format="%.12g")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("market", choices=["EU", "USA", "TR"])
    for arg in ["cache", "out"]:
        parser.add_argument(arg, type=Path)
    parser.add_argument("stage", choices=["vol", "periodi", "conferma"])
    parser.add_argument("end")
    parser.add_argument("--lock", type=Path)
    opt = parser.parse_args()
    run(opt.market, opt.cache, opt.out, opt.stage, opt.end, json.loads(opt.lock.read_text()) if opt.lock else {})
