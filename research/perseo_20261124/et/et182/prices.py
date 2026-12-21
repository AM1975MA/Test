"""Costruisce le tre griglie Q/D2 e controlla la proiezione su ET12 ed ET28.

Esecuzione locale: python -B et182/prices.py
Le matrici giornaliere comprendono le due liquidità. Come in ET12, close è
invece la storia non riempita su calendar, senza cash, con 70 sedute in più.
"""
import os
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tmp"
ET12 = ROOT / "et12"
DATA = ET12 / "dati" / "D2"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
import pandas as pd
from prova import rettifiche

# core crea et28/out già all'importazione. native non scrive e non lo usa.
def skip_output_dir(path, *args, **kwargs):
    if path != ROOT / "et28" / "out":
        raise PermissionError(path)


with patch.object(Path, "mkdir", skip_output_dir):
    from et28.core import native
import stima08 as model


EXTERNAL = ("dates", "calendar", "bm", "events", "g", "ud1", "uneg",
            "recovery", "risk_mode", "cooldown_rule")
MATRICES = ("O", "C", "PC", "L", "gap", "observed", "low_observed", "UH", "SA")
BASE = .055


def prices(market, ref, aux):
    # Q1: controlli di impronte, scala, griglia e sostituzione di tutte le
    # componenti OHLCV delle sole barre con scambi. Nessun innesto solo_prezzo.
    raw = rettifiche.carica(market)
    days = pd.DatetimeIndex(ref["dates"])
    calendar = pd.DatetimeIndex(ref["calendar"])
    dates = pd.DatetimeIndex(raw["dates"])
    end = dates.get_loc(days[-1]) + 1
    if not dates[end-len(calendar):end].equals(calendar) or not calendar[-len(days):].equals(days):
        raise ValueError(f"{market}: calendario Q non allineato a D2")
    names = raw["names"]
    ticks = np.concatenate((names, ref["tickers"][-2:]))
    if not pd.Index(ticks).is_unique or ref["bm"].item() not in names:
        raise ValueError(f"{market}: ticker duplicati o benchmark assente")
    q = {k: ref[k] for k in EXTERNAL}
    q.update(tickers=ticks, g7=aux["g7"], risk=aux["risk"])
    # u93/market.prepare: il riporto della chiusura parte dall'inizio di Q.
    op, cl, lo = (pd.DataFrame(raw[k][:end]) for k in ("open", "close", "low"))
    q["close"] = cl.to_numpy()[-len(calendar):]
    carried = cl.ffill()
    prev = carried.shift()

    def pad(frame, fill):
        return np.column_stack((frame.to_numpy()[-len(days):], np.full((len(days), 2), fill)))

    q["O"] = pad(op.fillna(prev).fillna(1.), 1.)
    q["L"] = pad(lo.fillna(prev).fillna(1.), 1.)
    q["C"] = pad(carried.fillna(1.), 1.)
    q["PC"] = pad(prev.fillna(1.), 1.)
    q["observed"] = pad(op.notna(), True)
    q["low_observed"] = pad(lo.notna(), True)
    q["gap"] = pad((op / prev - 1).fillna(0.), 0.)
    q["UH"] = q["SA"] = np.zeros_like(q["O"], dtype=bool)
    return q


def trail(q):
    # segnali.prepare: solo il periodo operativo, con filtro sui minimi.
    close = pd.DataFrame(q["C"]).where(q["low_observed"])
    vol = np.log(close).diff().rolling(21, min_periods=18).std().shift()
    q["width"] = np.clip(2 * np.sqrt(5) * vol.to_numpy(), .08, .18)
    up = (close > close.shift(5)).shift(1, fill_value=False)
    q["recover"] = (up & (close.shift() > close.shift(2).rolling(10).max())).to_numpy()


def brake(q, params):
    """simula06.signals, input08.data e regressori pre di stima08.features."""
    days = pd.DatetimeIndex(q["dates"])
    cl = pd.DataFrame(q["close"], index=q["calendar"], columns=q["tickers"][:-2])
    log = np.log(cl.where(cl > 0))
    j = cl.columns.get_loc(q["bm"].item())

    def lag(x):
        return x.shift().loc[days].to_numpy()

    def slope(n):
        t = np.arange(n, dtype=float)
        t -= t.mean()
        return lag(sum(x * log.shift(n-1-i) for i, x in enumerate(t)) / (t @ t))

    sigma = lag(log.diff().rolling(63, min_periods=50).std(ddof=1))
    q["sig"] = np.column_stack((sigma, np.zeros((len(days), 2))))
    bm = cl.iloc[:, j]
    alert = ((bm / bm.rolling(63, min_periods=50).max() <= .92) |
             (bm / bm.shift(5) <= .95)).shift(fill_value=False).loc[days].to_numpy()[:, None]
    scale = np.where(sigma > 0, sigma, np.nan)
    b5 = slope(5)
    draw = lag(log - log.rolling(63, min_periods=50).max())
    features = dict(log_sigma=np.log(scale), alert=alert.astype(float), slope5=b5 / scale,
                    slope_diff=(b5 - slope(21)) / scale, draw=draw / scale,
                    volratio=lag(log.diff().rolling(10, min_periods=8).std()) / scale,
                    market5=lag(log.iloc[:, j:j+1].diff(5)), marketdraw=draw[:, j:j+1])
    fields = [np.broadcast_to(features[k], sigma.shape) for k in model.PRE]
    start = days.get_loc(model.BEGIN)
    score = np.full_like(sigma, np.nan)
    months = days.to_period("M")
    for month in months[start:].unique():
        par = params.loc[month.to_timestamp()].loc[["intercept", *model.PRE]]
        mu, sd = par[["center", "scale"]].to_numpy()[1:].T
        rows = months == month
        x = np.stack([f[rows] for f in fields], axis=-1)
        p = model.predict(x, mu, sd, par[model.CLASSES].to_numpy())
        score[rows] = np.where(sigma[rows] > 0, p[..., 0] - p[..., 2], np.nan)
    # et28.core.native: freno giornaliero solo dal 3 gennaio 2022.
    wide = ~alert & np.isfinite(sigma) & ~(score >= .1)
    q["dist"] = np.full_like(q["O"], BASE)
    q["dist"][start:, :-2] = np.where(wide[start:], np.clip(3 * sigma[start:], BASE, .12), BASE)
    return score, alert


def check(market, path, ref, aux, score, alert):
    """Parità esatta, NaN nelle stesse posizioni. Una riga per ogni scarto."""
    u, _, _, dist = native(market)
    rows = []
    with np.load(path, allow_pickle=False) as q:
        names = ref["tickers"]
        ticks = q["tickers"]
        idx = pd.Index(ticks).get_indexer(names)
        if (idx < 0).any():
            raise ValueError(f"{market}: mancanti {names[idx < 0]}")
        dates = q["dates"]
        info = dict(market=market, days=len(dates), instruments=len(ticks)-2,
                    original=len(names)-2, corrections=rettifiche.N[market])

        def compare(key, x, y, source="ET12/D2", labels=names):
            if x.shape != y.shape:
                raise ValueError((market, key, x.shape, y.shape))
            diff = x != y
            if x.dtype.kind == "f":
                diff &= ~(np.isnan(x) & np.isnan(y))
            count = int(np.count_nonzero(diff))
            error = 0.
            if count:
                error = (float(np.max(np.nan_to_num(abs(x[diff] - y[diff]), nan=np.inf)))
                         if x.dtype.kind == "f" else 1.)
            tag = dict(info, key=key, source=source)
            rows.append(dict(tag, kind="check", cells=x.size, differences=count, max_abs=error))
            for loc in np.argwhere(diff):
                day = ticker = ""
                if key == "tickers":
                    ticker = labels[loc[0]]
                elif len(loc):
                    day = str((ref["calendar"] if key in ("close", "calendar") else dates)[loc[0]])[:10]
                    if len(loc) == 2:
                        ticker = labels[loc[1]]
                rows.append(dict(tag, kind="difference", date=day, ticker=ticker,
                                 actual=str(x[tuple(loc)]), expected=str(y[tuple(loc)])))

        with np.load(rettifiche.NPZ / f"{market}.npz") as raw:
            order = np.concatenate((raw["names"], names[-2:]))
            compare("tickers", ticks, order, "Q + cash", order)
        for key in EXTERNAL:
            compare(key, q[key], ref[key])
        for key in ("g7", "risk"):
            compare(key, q[key], aux[key], "ET12/aux")
        for key in MATRICES:
            compare(key, q[key][:, idx], ref[key])
        compare("close", q["close"][:, idx[:-2]], ref["close"])
        for key, value in (("dist", dist), ("width", u.width), ("recover", u.recover)):
            compare(key, q[key][:, idx], value, "ET28/native")
        compare("sig", q["sig"][:, idx[:-2]], u.c.sig, "ET28/native")
        compare("alert", alert.ravel(), u.c.ma.ravel(), "ET28/native")
        compare("score", score[:, idx[:-2]], u.score, "ET12/freno")
        compare("dist_cash", q["dist"][:, -2:], np.full((len(dates), 2), BASE), "cash", ticks[-2:])
    return rows


def main():
    params = pd.read_csv(ET12 / "results/D2_parametri.csv", parse_dates=["month"],
                         float_precision="round_trip")
    params = params[params.model == "pre"].set_index(["month", "feature"], verify_integrity=True)
    rows = []
    for market in ("USA", "EU", "TR"):
        with np.load(DATA / f"{market}.npz") as ref, np.load(DATA / f"{market}_aux.npz") as aux:
            q = prices(market, ref, aux)
            trail(q)
            score, alert = brake(q, params)
            path = OUT / f"prices_{market}.npz"
            np.savez_compressed(path, **q)
            print(market, q["O"].shape, *q, flush=True)
            del q
            rows.extend(check(market, path, ref, aux, score, alert))
    report = pd.DataFrame(rows)
    report.to_csv(OUT / "checkprices.csv", index=False)
    summary = report[report.kind == "check"]
    print(summary.groupby("market")[["cells", "differences", "max_abs"]].agg(
        {"cells": "sum", "differences": "sum", "max_abs": "max"}))
    if summary.differences.any():
        raise SystemExit("Scarti riportati in tmp/checkprices.csv")


if __name__ == "__main__":
    main()
