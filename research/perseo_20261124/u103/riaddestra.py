"""Refit the original U100 individual ridge with a different target and replay its top decile."""
import argparse
from collections import deque
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "u100"))
from rischio import History, weekly
from panel import frame
from gruppi import Ridge, local_data, rank
from conto import simulate

END = pd.Timestamp("2026-11-02")
PREFIX = pd.Timestamp("2025-06-30")
KEY = ["origine", "ticker"]
MODELS = ["U100", "U103"]


def winners(returns):
    """Fractional ties at the ceiling-10% boundary. Missing labels have no training weight."""
    valid = np.isfinite(returns)
    labels = np.full(len(returns), np.nan)
    if not valid.any():
        return labels
    k = (valid.sum() + 9) // 10
    threshold = np.partition(returns[valid], -k)[-k]
    above, ties = returns > threshold, returns == threshold
    labels[valid] = above[valid].astype(float)
    labels[ties] = (k - above.sum()) / ties.sum()
    assert np.isclose(np.nansum(labels), k)
    return labels


def predict(market, cache, out, cut):
    out.mkdir(exist_ok=True, parents=True)
    hist = History(market, cache, cut)
    weekly_state = weekly(hist, market, out)
    roster = frame(market, cache, cut)
    engines = [Ridge(5), Ridge(5)]
    pending = deque()
    scores = []
    for day, group in roster.groupby("date", sort=True):
        while pending and pending[0][0] < day:
            _, x, returns = pending.popleft()
            if np.isfinite(returns).sum() < 8:
                continue
            original = rank(returns)
            original[~np.isfinite(returns)] = np.nan
            w = np.ones(len(returns))
            for fit, labels in zip(engines, (original, winners(returns))):
                fit.add(x, labels, w)
        assert engines[0].n == engines[1].n
        t = hist.dates.get_loc(day) - 1
        assert (group.known == hist.dates[t]).all() and hist.dates[t] < day and group.family.is_unique
        ids = hist.tickers.get_indexer(group.ticker)
        assert ids.min() >= 0
        data, mom, _ = local_data(hist, t, ids, weekly_state[day][ids])
        x = data["neutra"]
        fallback = np.mean(np.column_stack([rank(v) for v in mom.T]), axis=1)
        if day.year >= 2020:
            row = pd.DataFrame(dict(origine=day, fine=group.end, ticker=group.ticker,
                                    esito=group.ret, mesi_fit=engines[0].n))
            for name, fit in zip(MODELS, engines):
                row[name] = fit.predict(x, fallback)
            scores.append(row)
        if pd.notna(group.end.iloc[0]):
            pending.append((group.end.iloc[0], x, group.ret.to_numpy()))
    return hist, pd.concat(scores, ignore_index=True)


def selected(g, model):
    return g.sort_values([model, "ticker"], ascending=[False, True]).head((len(g)+9)//10)


def score_months(scores):
    orders, months = [], []
    for day, g in scores.groupby("origine", sort=True):
        labels = pd.Series(winners(g.esito.to_numpy()), index=g.index)
        for model in MODELS:
            pick = selected(g, model)
            pick_orders = pick[KEY].assign(modello=model, scelta="decile", peso=1/len(pick))
            orders.append(pick_orders)
            if pd.isna(g.fine.iloc[0]):
                continue
            count = labels.sum()
            assert count > 0
            months.append(dict(origine=day, fine=g.fine.iloc[0], modello=model,
                               candidati=len(g), osservati=g.esito.count(), selezionati=len(pick),
                               vincitori=count, intercettati=labels.loc[pick.index].sum(),
                               quota=labels.loc[pick.index].sum()/count, mesi_fit=int(g.mesi_fit.iloc[0])))
    return pd.concat(orders, ignore_index=True), pd.DataFrame(months)


def check_original(scores, market):
    files = sorted((PROJECT/"u100/risultati").glob(f"punteggi_{market}_*.csv.gz"))
    raw = pd.concat([pd.read_csv(f, usecols=KEY+["fine", "esito", "neutra"], parse_dates=["origine", "fine"])
                     for f in files], ignore_index=True)
    new = scores.sort_values(KEY).reset_index(drop=True)
    raw = raw.sort_values(KEY).reset_index(drop=True)
    pd.testing.assert_frame_equal(new[KEY+["fine"]], raw[KEY+["fine"]])
    for a,b in [("U100","neutra"), ("esito","esito")]:
        np.testing.assert_allclose(new[a], raw[b], rtol=2e-10, atol=1e-12, equal_nan=True)
    for (_,g),(_,h) in zip(new.groupby("origine"), raw.groupby("origine")):
        assert set(selected(g,"U100").ticker) == set(selected(h,"neutra").ticker)
    return np.max(np.abs(new.U100 - raw.neutra))


def run(market, cache, work, result):
    dest = work/market
    hist, scores = predict(market, cache, dest, END)
    score_error = check_original(scores, market)
    orders, monthly = score_months(scores)
    orders.to_csv(dest/"scelte.csv.gz", index=False, float_format="%.15g")
    with np.load(cache/(market+".npz")) as f:
        opening = f["open"][:len(hist.dates)]
    simulate(hist, opening, market, dest)
    op = pd.read_csv(dest/"aperture.csv.gz", parse_dates=["data"]).rename(columns={"data":"origine"})
    op["netto"] = op.groupby("modello").apertura.shift(-1)/op.apertura-1
    monthly = monthly.merge(op[["origine","modello","netto"]], on=["origine","modello"], validate="one_to_one")
    assert len(monthly)==164 and monthly.netto.notna().all()
    old = pd.read_csv(PROJECT/"u101/risultati/ticker/rendimenti_mensili.csv.gz", parse_dates=["data","fine"])
    old = old[(old.mercato==market)&(old.modello=="individuale")&old.fine.notna()].sort_values("data")
    baseline = monthly[monthly.modello=="U100"].sort_values("origine")
    np.testing.assert_array_equal(baseline.origine, old.data)
    np.testing.assert_array_equal(baseline.fine, old.fine)
    np.testing.assert_allclose(baseline.netto, old.netto, rtol=1e-11, atol=2e-12)
    d = pd.read_csv(PROJECT/"u102/diagnosi_decile/diagnosi.csv", dtype={"periodo":str})
    for key, g in baseline.groupby(baseline.origine.dt.year):
        saved = d[(d.mercato==market)&(d.periodo==str(key))].vincitori_nel_primo_decile.iloc[0]
        np.testing.assert_allclose(g.quota.mean(), saved, atol=6e-9, rtol=0)
    # Repeat on physically truncated OHLCV files, censoring every immature following opening.
    cutcache = dest/"taglio"
    cutcache.mkdir(exist_ok=True)
    with np.load(cache/(market+".npz")) as f:
        take = pd.DatetimeIndex(f["dates"]) <= PREFIX
        np.savez_compressed(cutcache/(market+".npz"), **{k:f[k] if k=="names" else f[k][take] for k in f.files})
    _,short = predict(market, cutcache, dest/"prefisso", PREFIX)
    cols = KEY+MODELS+["mesi_fit"]
    left = scores[scores.origine<=PREFIX][cols].reset_index(drop=True)
    pd.testing.assert_frame_equal(left,short[cols].reset_index(drop=True),check_exact=True)
    result.mkdir(exist_ok=True, parents=True)
    signals = scores.copy()
    for model in MODELS:
        chosen = orders.loc[orders.modello.eq(model),KEY].assign(chosen=True)
        signals = signals.merge(chosen.rename(columns={"chosen":"scelto_"+model}), on=KEY, how="left", validate="one_to_one")
        signals["scelto_"+model] = signals["scelto_"+model].eq(True).astype(int)
    for year,g in signals.groupby(signals.origine.dt.year):
        g.to_csv(result/f"punteggi_{market}_{year}.csv.gz",index=False,float_format="%.12g",
                 compression={"method":"gzip","mtime":0})
    monthly.assign(mercato=market).to_csv(result/f"mesi_{market}.csv",index=False,float_format="%.15g")
    pd.DataFrame([dict(mercato=market, righe=len(scores), mesi_verificati=len(baseline), righe_prefisso=len(short),
                       max_scarto_punteggio=score_error,
                       max_scarto_netto=np.max(abs(baseline.netto.to_numpy()-old.netto.to_numpy())))]
                 ).to_csv(result/f"verifica_{market}.csv",index=False)
    print(market, "verificato", len(scores), "punteggi e", len(baseline), "rendimenti mensili",flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("market", choices=["EU","USA","TR"])
    for field in ["cache","work","result"]:
        p.add_argument(field,type=Path)
    opt = p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning)
        run(opt.market, opt.cache, opt.work, opt.result)
