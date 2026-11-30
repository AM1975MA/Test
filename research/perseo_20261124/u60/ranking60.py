"""Matched ETF predictions. Outcomes are joined only after ranks and pairs are fixed."""
import argparse
from itertools import combinations
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REVIEW = Path("review_src")
SCORE = "TOP2_CONTEXT_REVALUE_FUSION"
CUTOFF = pd.Timestamp("2026-07-01")
START = pd.Timestamp("2020-01-01")
sys.path.insert(0, str((REVIEW / "perseo_u31").resolve()))
from forward import price_bridge


def only(root, name):
    path, = root.rglob(name)
    return path


def scores(market, inputs):
    columns = ["signal_date", "ticker", "score"]
    if market == "USA":
        before = pd.read_csv(only(REVIEW / "OLC99_Economic_Top10_20261112", "USA_SCORES.csv.gz"),
                             usecols=["signal_date", "ticker", SCORE]).rename(columns={SCORE: "score"})
        with ZipFile(only(inputs, "OLC100_FORWARD_TOP2_20261112_VERIFICATO.zip")) as z:
            after = pd.read_csv(z.open("OLC100_FORWARD_TOP2_20261112/USA_OLC19_CONTEXTUAL_FORWARD_SCORES.csv"),
                                usecols=["signal_date", "ticker", SCORE]).rename(columns={SCORE: "score"})
    else:
        local = pd.read_csv(REVIEW / "PERSEO_U40/inputs/LOCAL_SCORES.csv.gz")
        before = local[local.market.eq(market)][columns]
        directory = "u55" if market == "EU" else "u59"
        suffix = ".csv" if market == "EU" else ".csv.gz"
        after = pd.read_csv(HERE.parent / directory / "results" / f"SCORES_LOCAL_{market}{suffix}")[columns]
    before = before[before.signal_date.lt("2026-07-01")]
    after = after[after.signal_date.ge("2026-07-01")]
    assert after.signal_date.nunique() == 4
    all_rows = pd.concat([before, after], ignore_index=True)
    all_rows.signal_date = pd.to_datetime(all_rows.signal_date)
    assert not all_rows.duplicated(["ticker", "signal_date"]).any()
    return all_rows


def prices(market, inputs, tr_cache):
    root = REVIEW / "u19_raw"
    if market == "TR":
        historical = root / "data/TR1846_OHLCV.npz"
        keys = ["dates", "names", "C", "O", "observed", "open_observed"]
        if not (tr_cache / "TAIL_TR.npz").exists():
            sys.path.insert(0, str(HERE.parent / "u59"))
            from rank59 import bridge
            tr_cache.mkdir(exist_ok=True, parents=True)
            trade = pd.read_csv(root / "data/TR1846_CLASSIFICATION.csv")
            with np.load(historical) as z:
                older = {k: z[k] for k in keys}
            with ZipFile(only(inputs, "PERSEO_U19_DATI_COMPLETI.zip")) as data, ZipFile(
                    only(inputs, "OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip")) as src:
                bridge(trade, older, data, src, tr_cache)
        with np.load(historical) as h, np.load(tr_cache / "TAIL_TR.npz") as t:
            names = h["names"]
            np.testing.assert_array_equal(t["names"], names)
            d = pd.DatetimeIndex(np.r_[h["dates"], t["dates"]])
            op = np.vstack([np.where(p["open_observed"], p["O"], np.nan) for p in (h, t)])
            cl = np.vstack([np.where(p["observed"], p["C"], np.nan) for p in (h, t)])
    else:
        count = {"USA": 149, "EU": 165}[market]
        with np.load(only(root, f"{market}{count}_ORIGINAL_STATE.npz")) as h:
            base = {k: h[k] for k in ("tickers", "dates", "O", "L", "C", "observed", "low_observed") if k in h}
        with ZipFile(only(inputs, "OLC100_20261112_SOURCE_FINAL.zip")) as src, ZipFile(
                only(inputs, "OLC100_CAPTURE_RECHECK_20261112.zip")) as overlap:
            panel, _ = price_bridge(base, market, src, overlap)
        d = pd.DatetimeIndex(panel["dates"])
        names = panel["tickers"][:count]
        mask = panel["observed"][:, :count]
        op = np.where(mask, panel["O"][:, :count], np.nan)
        cl = np.where(mask, panel["C"][:, :count], np.nan)
    assert d.is_unique and d.is_monotonic_increasing and len(set(names)) == len(names)
    return d, names, op, cl


def features(window):
    assert window.shape[0] == 64
    delta = np.diff(np.log(window), axis=0)
    obs = np.isfinite(delta)
    n = obs.sum(axis=0)
    up = ((delta > 0) & obs).sum(axis=0)
    trend = np.log(window[-1] / window[0])
    vol = pd.DataFrame(delta).std().to_numpy()
    return n, up, trend, vol


def choose_pairs(top, window):
    count, up, trend, vol = features(window)
    top = top.assign(n=count, up=up, trend=trend, vol=vol).reset_index(drop=True)
    span = top.score.max() - top.score.min()
    pairs = []
    for a, b in combinations(top.itertuples(), 2):
        if min(a.n, b.n) < 57 or not (a.trend > 0 and b.trend > 0 and a.vol > 0 and b.vol > 0):
            continue
        if b.Index - a.Index > 3 or a.score - b.score > .25 * span:
            continue
        if abs(a.trend - b.trend) > .05 or min(a.vol, b.vol) < .8 * max(a.vol, b.vol):
            continue
        direction = int(np.sign(a.up * b.n - b.up * a.n))
        pairs.append(dict(hi=a.ticker, lo=b.ticker, score_gap=a.score-b.score, rank_gap=b.Index-a.Index,
                          direction=direction))
    return top, pairs


def decision_dates(market, dates):
    # Some EU and Xetra opens precede the U44 rotation by one local session
    # when the US market is closed. Both endpoints follow the actual U44 calendar.
    sys.path.insert(0, str(Path("u47_robustezza").resolve()))
    from core47 import Study, new_context
    study = Study()
    state, days, *_ = new_context(study.previous, study.run27, study.stage, study.source, market)
    historical = days[np.asarray(state["events"], dtype=bool)]
    months = dates.to_period("M")
    first = dates[np.r_[True, months[1:] != months[:-1]]]
    stamps = historical[historical<CUTOFF].append(first[first>=CUTOFF])
    assert stamps.is_unique and stamps.is_monotonic_increasing
    positions = dates.get_indexer(stamps)
    assert np.all(positions>=0)
    return positions


def measure_market(market, inputs, tr_cache):
    dates, names, op, close = prices(market, inputs, tr_cache)
    source = scores(market, inputs)
    groups = {d: g for d, g in source.groupby("signal_date")}
    stamps = pd.DatetimeIndex(sorted(groups))
    names_ix = pd.Index(names)
    marks = decision_dates(market, dates)
    audit, rosters, pairs = [], [], []
    for k, end in zip(marks, marks[1:]):
        day = dates[k]
        if day < START or day >= pd.Timestamp("2026-11-01"):
            continue
        meta = dict(market=market, date=day, end=dates[end], period="STORIA" if day < CUTOFF else "ESTENSIONE")
        j = stamps.searchsorted(day) - 1
        entry = dict(meta, cutoff=dates[k-1], top=0, pairs=0, untied=0)
        audit.append(entry)
        if j < 0 or (day - stamps[j]).days > 7:
            continue
        known = stamps[j]
        frame = groups[known]
        top = frame[frame.ticker.isin(names_ix) & np.isfinite(frame.score)].sort_values(
            ["score", "ticker"], ascending=[False, True]).head(10)[["ticker", "score"]]
        lookup = names_ix.get_indexer(top.ticker)
        # Isolate the complete input used by the selector from the outcome arrays.
        window = close[k-64:k, lookup].copy()
        roster, decisions = choose_pairs(top, window)
        cutoff_input = close[:k, :][:, lookup][-64:]
        pd.testing.assert_frame_equal(roster, choose_pairs(top, cutoff_input)[0])
        assert decisions == choose_pairs(top, cutoff_input)[1] and known < day and dates[k-1] < day
        entry.update(known=known, top=len(top), pairs=len(decisions), untied=sum(r["direction"] != 0 for r in decisions))
        rosters.extend(dict(meta, known=known, rank=i+1, **row) for i, row in enumerate(roster.to_dict("records")))
        for row in decisions:
            ix = names_ix.get_indexer([row["hi"], row["lo"]])
            for lag in (0, 1):
                gross = np.log(op[end+lag, ix] / op[k+lag, ix])
                contrast = gross[0] - gross[1]
                sign = row["direction"]
                inc = -contrast if sign < 0 else (0. if np.isfinite(contrast) else np.nan)
                pairs.append(dict(meta, known=known, **row, lag=lag, entry=dates[k+lag], exit=dates[end+lag],
                                  ret_hi=gross[0], ret_lo=gross[1], edge=sign*contrast if sign else np.nan,
                                  inc=inc, observable=bool(np.isfinite(contrast))))
    return audit, rosters, pairs


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--inputs", type=Path, required=True)
    cli.add_argument("--tr-cache", type=Path, default=Path("cache_tr"))
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.mkdir(exist_ok=True, parents=True)
    tables = [[], [], []]
    for market in ("USA", "EU", "TR"):
        for dest, rows in zip(tables, measure_market(market, opt.inputs, opt.tr_cache), strict=True):
            dest.extend(rows)
    for name, rows in zip(("COPERTURA", "TOP10", "COPPIE"), tables):
        pd.DataFrame(rows).to_csv(opt.out / f"{name}.csv", index=False)


if __name__ == "__main__":
    main()
