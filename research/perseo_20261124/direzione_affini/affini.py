"""Affinità stimata prima della finestra di segnale, con calendario e universo nativi."""
from pathlib import Path
import sys
import warnings
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT / "informazione_barre"))
from estrai import OUT as INPUT, KEY, CUT, WORK, market, load_csv, save

OUT = HERE / "risultati"
OUT.mkdir(exist_ok=True)
OWN = ["proprio5", "proprio21"]
PEER = ["gruppo5", "anticipo"]


def correlations(matrix):
    """Correlazione esatta sulle osservazioni comuni, anche con barre mancanti."""
    valid = np.isfinite(matrix).astype(float)
    x = np.where(valid.astype(bool), matrix, 0)
    count = valid.T @ valid
    sums = x.T @ valid
    square = (x*x).T @ valid
    with np.errstate(divide="ignore", invalid="ignore"):
        variance = square - sums**2 / count
        cov = x.T @ x - sums * sums.T / count
        den = np.sqrt(np.maximum(0, variance) * np.maximum(0, variance.T))
        return np.where((count >= 100) & (den > 1e-12), np.clip(cov / den,-1,1), np.nan)


def lag_corr(x, y):
    valid = np.isfinite(x) & np.isfinite(y)
    if valid.sum() < 90:
        return np.nan
    a, b = x[valid], y[valid]
    a, b = a-a.mean(), b-b.mean()
    den = np.linalg.norm(a) * np.linalg.norm(b)
    return (a @ b) / den if den > 1e-10 else np.nan


def moments(closes):
    """La colonna finale è il benchmark locale. L'ultima riga è la chiusura nota."""
    daily = np.diff(np.log(np.where(closes>0,closes,np.nan)), axis=0)
    assert len(daily) == 131
    market_return, fund = daily[:, -1:], daily[:, :-1]
    history, market_hist = fund[:-5], market_return[:-5]
    available = np.isfinite(history) & np.isfinite(market_hist)
    n = available.sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        mean_f = np.nanmean(np.where(available, history, np.nan), axis=0)
        mean_m = np.nanmean(np.where(available, market_hist, np.nan), axis=0)
        df = np.where(available, history-mean_f, np.nan)
        dm = np.where(available, market_hist-mean_m, np.nan)
        denom = np.nansum(dm**2, axis=0)
        beta = np.where((n >= 100) & (denom > 1e-12), np.nansum(dm*df, axis=0)/denom, np.nan)
        residual = fund-mean_f-beta*(market_return-mean_m)
        sigma = np.nanstd(residual[:-5], axis=0)
        residual /= np.where(sigma > 1e-9, sigma, np.nan)
        own = {k:np.where(np.isfinite(residual[-length:]).sum(axis=0) >= need,
                          np.nanmean(residual[-length:],axis=0), np.nan)
               for k, length, need in [(OWN[0],5,4),(OWN[1],21,17)]}
    return history, residual, own


def graph(closes, tickers):
    raw, z, values = moments(closes)
    # Stabilizza le parità numeriche fra cloni anche cambiando l'unità di prezzo.
    corr, corr_raw = np.round(correlations(z[:-5]),12), np.round(correlations(raw),12)
    size = len(tickers)
    assert list(tickers) == sorted(tickers)
    peers = []
    counts = np.zeros(size, dtype=int)
    for k in PEER:
        values[k] = np.full(size, np.nan)
    for j in range(size):
        row = corr[j]
        eligible = np.flatnonzero((row >= .15) & (row <= .9) & (np.abs(corr_raw[j]) <= .97))
        choices = eligible[np.argsort(-row[eligible],kind="stable")]
        chosen = []
        for candidate in choices:
            if len(chosen) and not (np.abs(corr_raw[candidate,chosen]) <= .97).all():
                continue
            chosen.append(candidate)
            if len(chosen) == 5:
                break
        counts[j] = len(chosen)
        peers.append("|".join(tickers[k] for k in chosen))
        if len(chosen) < 3:
            continue
        mult = z[:,chosen]
        count = np.isfinite(mult).sum(axis=1)
        group = np.divide(np.nansum(mult,axis=1), count, out=np.full(len(z),np.nan), where=count>=3)
        if np.isfinite(group[-5:]).sum() < 4:
            continue
        values[PEER[0]][j] = np.nanmean(group[-5:])
        x,y = group[:-5],z[:-5,j]
        asym = lag_corr(x[:-1],y[1:])-lag_corr(y[:-1],x[1:])
        values[PEER[1]][j] = group[-1]*asym
    return values, peers, counts


def extract(span):
    base = load_csv(INPUT / f"variabili_{span}.csv.gz")
    rows = []
    for m,block in base.groupby("market"):
        with np.load(WORK/"corrette"/f"{m}.npz") as f:
            dates = pd.DatetimeIndex(f["dates"])
            end = dates.searchsorted(CUT, side="right") if span=="prefix" else len(dates)
            dates = dates[:end]
            prices = f["close"][:end]
            ids = pd.Index(f["names"])
        for date, data in block.groupby("date"):
            g = data.sort_values("ticker")
            known = g.known.unique()
            assert len(known)==1 and known[0]<date
            last = dates.get_loc(known[0])
            assert last >= 131 and date in dates
            tickers = g.ticker.tolist()
            assert len(set(tickers))==len(tickers)
            idx = ids.get_indexer(tickers+[market.BM[m]])
            assert idx.min()>=0
            values, peers, counts = graph(prices[last-131:last+1,idx],tickers)
            out = g[KEY+["known"]].copy()
            out["peers"],out["n_peers"] = peers,counts
            for key, x in values.items():
                out[key+"_raw"] = x
                out[key] = out[key+"_raw"].rank(pct=True).sub(.5).fillna(0.)
            rows.append(out)
    result = pd.concat(rows,ignore_index=True).sort_values(KEY).reset_index(drop=True)
    save(result,OUT/f"variabili_{span}.csv.gz")
    return result


if __name__=="__main__":
    full = extract("full")
    prefix = extract("prefix")
    pd.testing.assert_frame_equal(full.loc[full.date<=CUT].reset_index(drop=True),prefix)
    print("Righe estratte e riprodotte sul prefisso",len(full),len(prefix),flush=True)
