"""Continue the frozen U19 Trade Republic feature and ranking streams."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path
import sys
import warnings
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BEGIN = pd.Timestamp("2026-07-01")
END = pd.Timestamp("2026-11-13")
JUNE = BEGIN - pd.Timedelta(days=1)
NEW = pd.to_datetime(["2026-07-31", "2026-08-31", "2026-09-30", "2026-10-30"])
BM = "IE00B5BMR087"
OHLCV = ["Open", "High", "Low", "Close", "Volume"]


def quotes(archive, symbol):
    with archive.open(f"OLC108/data/prices/{symbol}.csv.gz") as file, gzip.GzipFile(fileobj=file) as blob:
        return pd.read_csv(blob, parse_dates=["date"], index_col="date", float_precision="round_trip")


def bridge(trade, older, u19_data, source, output):
    dates = pd.DatetimeIndex(older["dates"])
    assert dates[-1] == BEGIN
    names = older["names"]
    np.testing.assert_array_equal(names, trade["isin"])
    frames = output / "frames"
    frames.mkdir(exist_ok=True)
    lookup = {r["isin"]: r for r in json.loads(source.read("OLC108/data/DOWNLOAD_MANIFEST.json"))}
    excluded = json.loads(source.read("OLC108/data/SOURCE_SERIES_QUARANTINE.json"))
    flagged = pd.DataFrame(json.loads(source.read("OLC108/data/SOURCE_BAR_QUARANTINE.json")))
    barred = {i: pd.DatetimeIndex(g.date) for i, g in flagged.groupby("isin")}
    benchmark = quotes(source, trade.set_index("isin").loc[BM, "symbol"])
    new_days = benchmark.index[(benchmark.index > BEGIN) & (benchmark.index <= END)]
    assert new_days[-1] == END and new_days.is_unique and new_days.is_monotonic_increasing
    shape = (len(new_days), len(names))
    tail = {key: np.full(shape, np.nan) for key in "OCHLV"}
    seen, opened = np.zeros(shape, bool), np.zeros(shape, bool)
    audit = []
    for j, row in enumerate(trade.itertuples()):
        market = lookup[row.isin]
        assert market["symbol"] == market["provider_symbol"] == row.symbol
        assert market["provider_currency"] == "EUR" and market["exchange"] == "XETRA"
        assert row.isin not in excluded
        history = quotes(source, row.symbol)
        available = older["observed"][:, j] | older["open_observed"][:, j]
        common = dates[available][-100:].intersection(history.index)
        ix = dates.get_indexer(common)
        check = older["observed"][ix, j]
        assert check.sum() >= 3, row
        ratios = older["C"][ix[check], j] / history.loc[common[check], "adj_close"].to_numpy()
        scale = float(np.median(ratios))
        close_error = float(np.max(np.abs(ratios / scale - 1)))
        anchor_open = older["open_observed"][ix, j]
        open_error = float(np.max(np.abs(
            older["O"][ix[anchor_open], j] / history.loc[common[anchor_open], "adj_open"].to_numpy() / scale - 1)))
        assert max(close_error, open_error) <= 1e-11, (row, close_error, open_error)
        # Use the original OLC108 archive-quality masks. Opening validity is independent of intraday geometry.
        month = history.reindex(new_days)
        first = pd.Timestamp(market["listing_first_date"]) if market["listing_first_date"] else dates[0]
        gate = ((new_days >= first) & ~new_days.isin(barred.get(row.isin, ()))
                & np.isfinite(month.volume) & month.volume.gt(0))
        seen[:, j] = gate & month.observed.eq(True)
        gain = month.adj_close / month.close
        opened[:, j] = gate & np.isfinite(gain) & gain.gt(0) & np.isfinite(month.adj_open) & month.adj_open.gt(0)
        for key, label, mask in (("O", "adj_open", opened), ("H", "adj_high", seen), ("L", "adj_low", seen),
                                 ("C", "adj_close", seen), ("V", "volume", seen)):
            values = month[label].to_numpy()
            tail[key][:, j] = np.where(mask[:, j], values if key == "V" else scale * values, np.nan)
        fresh = seen[:, j] & opened[:, j] & np.isfinite(tail["H"][:, j]) & np.isfinite(tail["L"][:, j])
        fresh &= (tail["H"][:, j] > 0) & (tail["L"][:, j] > 0)
        future = pd.DataFrame({col: tail[key][:, j] for col, key in zip(OHLCV, "OHLCV")}, index=new_days).loc[fresh]
        with u19_data.open(f"data/frames/{row.isin}.pkl") as f:
            primed = pd.read_pickle(f)
        assert primed.index[-1] <= BEGIN and primed.index.is_unique
        pd.concat([primed, future]).to_pickle(frames / f"{row.isin}.pkl")
        audit.append(dict(isin=row.isin, symbol=row.symbol, overlap_close=int(check.sum()),
                          overlap_open=int(anchor_open.sum()), close_error=close_error, open_error=open_error,
                          scale=scale, opens=int(opened[:, j].sum()), closes=int(seen[:, j].sum()),
                          contributes_features=int(fresh.sum())))
    np.savez_compressed(output / "TAIL_TR.npz", dates=new_days.to_numpy(), names=names, **tail,
                        observed=seen, open_observed=opened)
    pd.DataFrame(audit).to_csv(output / "RACCORDO_ISIN.csv", index=False)
    print("TR archive compared", len(audit), len(new_days), "opens and closes", opened.sum(), seen.sum(), flush=True)
    return new_days, tail["C"]


def build_panels(p19, keys, dates, stage, close, anchors):
    p19.DATA = stage
    np.save(stage / "TR_DATES.npy", dates.to_numpy())
    close[BM].dropna().to_pickle(stage / "TR_BENCH.pkl")
    parts, hybrid = [], []
    with ProcessPoolExecutor(max_workers=8, initializer=p19.initialize) as pool:
        for count, (c, h) in enumerate(pool.map(p19.one, keys, chunksize=8), 1):
            parts.append(c)
            hybrid.append(h)
            if count % 400 == 0:
                print("TR features", count, flush=True)
    compact = pd.concat(parts, ignore_index=True).replace([np.inf, -np.inf], np.nan)
    features = p19.FEATURES
    for key in [f for f in features if not f.endswith(("_pct", "_dev"))]:
        if key + "_pct" in features:
            compact[key + "_pct"] = compact.groupby("signal_date")[key].rank(pct=True)
        if key + "_dev" in features:
            wide = compact.pivot(index="signal_date", columns="ticker", values=key)
            values = p19.kernel.cs_robust_dev(wide).stack(dropna=False).rename(key + "_dev").reset_index()
            compact = compact.merge(values, on=["signal_date", "ticker"], validate="one_to_one")
    compact["eligible"] = compact[features].notna().sum(axis=1) >= 30
    p19.PANELS = anchors
    groups = p19.membership(close, compact)
    h = pd.concat(hybrid, ignore_index=True).merge(groups, on=["signal_date", "ticker"],
                                                  validate="one_to_one").replace([np.inf, -np.inf], np.nan)
    columns = [c for c in h if c not in ("signal_date", "ticker", "source_date", "cluster_id")]
    ranks = {c + "_rank": h.groupby("signal_date")[c].rank(pct=True) for c in columns}
    h = pd.concat([h, pd.DataFrame(ranks)], axis=1)
    stacked = h.groupby(["signal_date", "cluster_id"])
    added = {}
    for key in ["ret_21", "ret_63", "ret_126", "vol_63", "acc_5_21", "eff_63", "signed_volume21"]:
        cluster_mean = stacked[key].transform("mean")
        added[f"cluster_{key}_mean"] = cluster_mean
        added[f"{key}_vs_cluster"] = h[key] - cluster_mean
        added[f"{key}_cluster_rank"] = stacked[key].rank(pct=True)
        added[f"cluster_{key}_univ_rank"] = cluster_mean.groupby(h.signal_date).rank(pct=True)
    for horizon in (21, 63):
        added[f"cluster_breadth{horizon}"] = h[f"ret_{horizon}"].gt(0).groupby(
            [h.signal_date, h.cluster_id]).transform("mean")
    h = pd.concat([h, pd.DataFrame(added)], axis=1)
    columns = [c for c in h if (c.startswith("cluster_") or c.endswith(("_vs_cluster", "_cluster_rank")))
               and c + "_rank" not in h and pd.api.types.is_numeric_dtype(h[c])]
    h = pd.concat([h, pd.DataFrame({c + "_rank": h.groupby("signal_date")[c].rank(pct=True) for c in columns})], axis=1)
    return compact, h, groups


def anchors(score55, u19, eu_root, stage):
    from paths19 import PANELS

    stage.mkdir(exist_ok=True)
    generated = eu_root / "rank_cache"
    if not (generated / "EU_CLUSTERS.csv").exists():
        generated.mkdir(exist_ok=True)
        score55.rebuild(eu_root / "captures", u19, generated)
    months = pd.read_csv(PANELS / "EU_CLUSTERS.csv", parse_dates=["signal_date"])
    new_months = pd.read_csv(generated / "EU_CLUSTERS.csv", parse_dates=["signal_date"])
    pd.concat([months.loc[months.signal_date.le(JUNE)], new_months.loc[new_months.signal_date.gt(JUNE)]],
              ignore_index=True).to_csv(stage / "EU_CLUSTERS.csv", index=False)
    close = pd.read_pickle(PANELS / "EU_CLOSE.pkl")
    more = pd.read_pickle(generated / "EU_CLOSE.pkl")
    np.testing.assert_array_equal(close.columns, more.columns)
    pd.concat([close.loc[:JUNE], more.loc[more.index > JUNE]]).to_pickle(stage / "EU_CLOSE.pkl")
    return stage



def verify_prefix(p19, score55, u19, stage, close, trade, prior, scores):
    cutoff = pd.Timestamp("2026-09-30")
    next_open = close.index[close.index.searchsorted(cutoff, side="right")]
    prefix = stage / "prefix"
    (prefix / "frames").mkdir(parents=True, exist_ok=True)
    for isin in trade["isin"]:
        frame = pd.read_pickle(stage / "frames" / f"{isin}.pkl").loc[:next_open].copy()
        frame.loc[frame.index > cutoff, OHLCV[:4]] *= 1.19
        frame.to_pickle(prefix / "frames" / f"{isin}.pkl")
    truncated = close.loc[:next_open].copy()
    truncated.loc[next_open] *= 1.19
    source = stage / "eu_anchors"
    local = prefix / "eu_anchors"
    local.mkdir(exist_ok=True)
    eu = pd.read_pickle(source / "EU_CLOSE.pkl").loc[:next_open].copy()
    eu.loc[eu.index > cutoff] *= 1.19
    eu.to_pickle(local / "EU_CLOSE.pkl")
    membership = pd.read_csv(source / "EU_CLUSTERS.csv", parse_dates=["signal_date"])
    membership.loc[membership.signal_date.le(cutoff)].to_csv(local / "EU_CLUSTERS.csv", index=False)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FutureWarning)
        warnings.simplefilter("ignore", RuntimeWarning)
        selected = pd.DatetimeIndex([JUNE]).append(NEW[NEW <= cutoff])
        cp, hp, _ = build_panels(p19, trade["isin"], selected, prefix, truncated, local)
    records = pd.concat([prior.query("signal_date < @JUNE"), score55.predict(u19, cp, hp, market="TR")],
                        ignore_index=True)
    prefix_scores, _ = score55.fuse(u19, records, None, market="TR", benchmark=truncated[BM].dropna())
    keys = ["signal_date", "ticker"]
    subset = prefix_scores.query("signal_date >= @JUNE").sort_values(keys).reset_index(drop=True)
    expect = scores.loc[scores.signal_date.le(cutoff), subset.columns].sort_values(keys).reset_index(drop=True)
    pd.testing.assert_frame_equal(subset, expect, check_exact=True)
    return dict(prefix_through=str(cutoff.date()), future_quote_perturbed=str(next_open.date()),
                exact_prefix_scores=len(subset))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--u19-data", type=Path, required=True)
    parser.add_argument("--olc108", type=Path, required=True)
    parser.add_argument("--eu-root", type=Path, default=Path("u55_data"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--verify-prefix", action="store_true")
    opt = parser.parse_args()
    eu_root, stage = opt.eu_root.resolve(), opt.output.resolve()
    stage.mkdir(parents=True, exist_ok=True)
    u19 = eu_root / "u19"
    sys.path[:0] = [str(u19), str(HERE.parent / "u55")]
    import score55
    sys.path.insert(0, str(score55.unique(u19 / "rebuild", "frontier_helpers.py").parent))
    import prepare19 as p19

    with ZipFile(opt.u19_data) as data, ZipFile(opt.olc108) as source:
        trade = pd.read_csv(data.open("data/TR1846_CLASSIFICATION.csv"))
        assert len(trade) == 1846 and trade.tradable.all()
        with np.load(data.open("data/TR1846_OHLCV.npz"), allow_pickle=False) as frozen:
            older = {k: frozen[k] for k in ("dates", "names", "C", "O", "observed", "open_observed")}
        new_days, new = bridge(trade, older, data, source, stage)
        raw_dates = pd.DatetimeIndex(older["dates"]).append(new_days)
        close = pd.DataFrame(np.vstack([older["C"], new]), index=raw_dates, columns=older["names"])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", FutureWarning)
            warnings.simplefilter("ignore", RuntimeWarning)
            cp, hp, groups = build_panels(p19, trade["isin"], pd.DatetimeIndex([JUNE]).append(NEW),
                                          stage, close, anchors(score55, u19, eu_root, stage / "eu_anchors"))
        old_groups = pd.read_csv(data.open("data/TR_CLUSTERS.csv"), parse_dates=["signal_date"]).query("signal_date == @JUNE")
    keys = ["signal_date", "ticker"]
    pd.testing.assert_frame_equal(old_groups.sort_values(keys).reset_index(drop=True),
                                 groups.loc[groups.signal_date.eq(JUNE)].sort_values(keys).reset_index(drop=True))
    parts = score55.predict(u19, cp, hp, market="TR")
    prior = pd.read_pickle(u19 / "results/fits/TR_2026/PREDICTIONS.pkl").query("market == 'TR'").drop(columns="market")
    reference = prior.query("signal_date == @JUNE").sort_values(keys).reset_index(drop=True)
    june = parts.query("signal_date == @JUNE").sort_values(keys).reset_index(drop=True)
    pd.testing.assert_frame_equal(reference[keys], june[keys])
    exact_cols = ["RETURN", "C21", "C42", "C63", "ORIGINAL_P15"]
    np.testing.assert_allclose(reference[exact_cols], june[exact_cols], atol=1e-12, rtol=0.)
    panel = pd.concat([prior.query("signal_date < @JUNE"), parts], ignore_index=True)
    scores, model = score55.fuse(u19, panel, None, market="TR", benchmark=close[BM].dropna())
    legacy = pd.read_csv("review_src/PERSEO_U40/inputs/LOCAL_SCORES.csv.gz", parse_dates=["signal_date"],
                         float_precision="round_trip").query("market=='TR' and signal_date == @JUNE")
    scores = scores.loc[scores.signal_date.ge(JUNE)].sort_values(
        ["signal_date", "score", "ticker"], ascending=[True, False, True])
    scores["rank"] = scores.groupby("signal_date").cumcount() + 1
    aligned = scores.query("signal_date == @JUNE").sort_values(keys).reset_index(drop=True)
    legacy = legacy.sort_values(keys).reset_index(drop=True)
    pd.testing.assert_frame_equal(aligned[keys], legacy[keys])
    np.testing.assert_allclose(aligned.score, legacy.score, atol=1e-12, rtol=0.)
    assert scores.query("signal_date == @JUNE").ticker.tolist() == legacy.sort_values(
        ["score", "ticker"], ascending=[False, True]).ticker.tolist()
    scores.to_csv(stage / "SCORES_LOCAL_TR.csv", index=False)
    out = dict(june_rows=len(aligned), max_score_error=float(abs(aligned.score - legacy.score).max()),
               counts={str(k.date()): int(n) for k, n in scores.groupby("signal_date").size().items()},
               fit_cutoff=model["cutoff"], latest_training_exit=model["max_exit"],
               archive_olc108=score55.digest(opt.olc108), archive_u19_data=score55.digest(opt.u19_data))
    if opt.verify_prefix:
        out.update(verify_prefix(p19, score55, u19, stage, close, trade, prior, scores))
    (stage / "QA_RANKING.json").write_text(json.dumps(out, indent=2) + "\n")
    print(out, flush=True)


if __name__ == "__main__":
    main()
