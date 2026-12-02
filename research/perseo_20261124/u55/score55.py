"""Regenerate EU165 U19 LOCAL with the archived 2026 models and original feature code."""

import argparse
import hashlib
import inspect
import json
from pathlib import Path
import sys
from unittest.mock import patch
from zipfile import ZipFile

import joblib
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BEGIN = pd.Timestamp("2026-07-01")
END = pd.Timestamp("2026-11-12")
MONTHS = pd.DatetimeIndex(["2026-07-31", "2026-08-31", "2026-09-30", "2026-10-30"])
FIELDS = ["Open", "High", "Low", "Close", "Volume"]
ARCHIVES = {
    "OLC100_20261112_SOURCE_FINAL.zip": "7dd938b0f662998dce7e4d83aec7516d99bd14b72e37a4c1aa8e54675504dfb0",
    "OLC100_CAPTURE_RECHECK_20261112.zip": "69c9dedb9013e8fb8bf1df94b07c61f8ecdbb0a94a6e663ff75ba1b3738119df",
    "OLC100_FORWARD_TOP2_20261112_VERIFICATO.zip": "c7dbf293880ffcb1b7fdd1fd332a3ed3292dbd7a7625f34bc03aae7dd07b1be5",
    "PERSEO_U19_MODELLI_EU.zip": "af7cd9cb1ca654c5428d64bfea7038d744e3439eaf26d9e960cd1204e7b67ef6",
    "EU_Original39_RH50_Checkpoint_20261031.zip": "826d2b03865e58317e6edb4aa920cc309d3fcfa164d3779499a648b1620b98b8",
    "OLC07_Calendario_Risultati_20261101.zip": "0e7494b173d769394900876ac1d3e6c45388294d1635dd63f8ccb4128322e2c8",
    "OLC08_01_Pannelli_Verificati_20261101.zip": "945faa5816aa627c398244d1b2a599fc2ba31f35fa6d789379264b0912d0be02",
}


def unique(root, glob):
    items = list(root.rglob(glob))
    if len(items) != 1:
        raise ValueError(f"Expected one {glob} under {root}, found {len(items)}")
    return items[0]


def digest(file):
    with file.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def archive(root, name):
    path = unique(root, name)
    expect = ARCHIVES.get(name)
    if expect is not None and digest(path) != expect:
        raise ValueError(f"Archive hash differs for {name}")
    return path


def read_prices(root, native):
    universe = pd.read_csv(native / "input/universe.csv")
    assert universe.ticker.nunique() == len(universe) == 165
    frames, audit = {}, []
    with ZipFile(archive(root, "OLC100_20261112_SOURCE_FINAL.zip")) as bars:
        for ticker in universe.ticker:
            legacy = pd.read_csv(native / "prices" / f"{ticker}.csv", index_col=0, parse_dates=True,
                                 float_precision="round_trip").sort_index().loc[:BEGIN, FIELDS]
            with bars.open(f"quotes/EU_{ticker}.csv") as f:
                new = pd.read_csv(f, index_col="date", parse_dates=True, float_precision="round_trip")
            assert new.index.is_unique and new.index.is_monotonic_increasing
            assert new.index.min() > BEGIN and new.index.max() <= END
            appended = new[[f"adj_{name.lower()}" for name in FIELDS[:4]]].mul(new.bridge_scale_only, axis=0)
            appended.columns = FIELDS[:4]
            appended["Volume"] = new.Volume
            # The ranking uses the original positivity filter. The replay separately
            # excludes lows flagged by the source from stop execution.
            full = pd.concat([legacy, appended])
            assert full.index.is_unique and full.index.is_monotonic_increasing
            ok = np.isfinite(full[FIELDS[:4]]).all(axis=1) & full[FIELDS[:4]].gt(0).all(axis=1)
            frames[ticker] = full.loc[ok]
            audit.append(dict(ticker=ticker, rows=int(len(legacy)), after_june=int(ok.loc[appended.index].sum()),
                              flagged_raw=int(new.raw_ohlc_invalid.sum()), last_bar=new.index.max(),
                              scale=float(new.bridge_scale_only.iloc[0])))
    return frames, universe, audit


def continuation(function, history, full_dates):
    source = inspect.getsource(function)
    replacements = {
        "    seed: int = DEFAULT_SEED,\n": "    seed: int = DEFAULT_SEED,\n    initial_members=None,\n    ordinal_offset=0,\n",
        "    previous_dynamic_members = {}": "    previous_dynamic_members = {k: set(v) for k, v in initial_members.items() if k != 0}",
        "    previous_defensive_members = set()": "    previous_defensive_members = set(initial_members.get(0, ()))",
        "seed + date_number,": "seed + date_number + ordinal_offset,",
    }
    for before, after in replacements.items():
        assert source.count(before) == 1
        source = source.replace(before, after)
    scope = dict(function.__globals__)
    exec(compile(source, "<verified persistent cluster continuation>", "exec"), scope)
    build = scope[function.__name__]

    def cluster(close, panel, dates, categories, seed):
        start = full_dates.get_loc(dates[0])
        last = history.loc[history.signal_date.eq(full_dates[start - 1])]
        assert not last.empty and history.signal_date.max() == BEGIN - pd.Timedelta(days=1)
        state = last.groupby("cluster_id").ticker.apply(set).to_dict()
        result = build(close, panel, dates, categories, seed=seed, initial_members=state, ordinal_offset=start)
        old = history.loc[history.signal_date.isin(dates)].sort_values(["signal_date", "ticker"]).reset_index(drop=True)
        new = result.membership.loc[result.membership.signal_date.lt(BEGIN)].sort_values(
            ["signal_date", "ticker"]).reset_index(drop=True)
        pd.testing.assert_frame_equal(new, old, check_dtype=False)
        return result

    return cluster


def rebuild(captures, u19, cache, last_signal=None):
    from paths19 import CAL, VENDOR

    sys.path[:0] = [str(CAL), str(unique(u19 / "rebuild", "frontier_helpers.py").parent)]
    from calendar_contract import shifted_monthly_signals
    import calendar_rebuild as cal

    frames, universe, audit = read_prices(captures, unique(u19 / "rebuild", "EU165_SPECIALISTS_20261029"))
    if last_signal is not None:
        # Retain one next opening to satisfy the archival calendar writer and
        # deliberately change its prices. Only the past should affect scores.
        next_day = last_signal + pd.Timedelta(days=1)
        for ticker, history in frames.items():
            clipped = history.loc[:next_day].copy()
            clipped.loc[clipped.index > last_signal, FIELDS[:4]] *= 1.25
            frames[ticker] = clipped
    with ZipFile(archive(captures, "OLC08_01_Pannelli_Verificati_20261101.zip")) as old:
        with old.open("parents/olc07_calendar_20261101/phases/P0/results/calendar/EU_CLUSTERS.csv") as f:
            history = pd.read_csv(f, parse_dates=["signal_date"])
    master = pd.DatetimeIndex(sorted(set().union(*(f.index for f in frames.values()))))
    end = END if last_signal is None else last_signal
    full_dates = shifted_monthly_signals(master, 0, end)
    dates = full_dates[full_dates >= pd.Timestamp("2026-04-01")]
    assert dates[dates >= BEGIN].equals(MONTHS[MONTHS <= end])
    assert VENDOR.joinpath("scripts/build_ma3_panel_source_only.py").is_file()
    cluster = continuation(cal.build_persistent_membership, history, full_dates)
    with patch.multiple(cal, OUT=cache, VENDOR=VENDOR, raw_frames=lambda _: (frames, universe),
                        build_persistent_membership=cluster), patch(
                            "calendar_contract.shifted_monthly_signals", return_value=dates):
        cal.build("EU")
    compact = pd.read_pickle(cache / "EU_COMPACT.pkl")
    # U19 prepare19 recalculates RSI on each unpadded ticker's own sessions.
    for ticker, rows in compact.groupby("ticker").groups.items():
        delta = frames[ticker].Close.diff()
        up = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
        down = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
        rsi = 100 - 100 / (1 + up / down.replace(0, np.nan))
        rsi = rsi.mask((down == 0) & (up > 0), 100).mask((down == 0) & (up == 0), 50)
        compact.loc[rows, "rsi14"] = rsi.reindex(compact.loc[rows, "source_date"]).to_numpy()
    compact["rsi14_pct"] = compact.groupby("signal_date").rsi14.rank(pct=True)
    return compact, pd.read_pickle(cache / "EU_HYBRID.pkl"), pd.read_pickle(cache / "EU_CLOSE.pkl"), audit


def predict(u19, compact, hybrid, market="EU"):
    import xgboost as xgb

    model_dir = u19 / "rebuild/results/fits" / f"{market}_2026"
    fit = json.loads((model_dir / "DONE.json").read_text())
    audit = json.loads((model_dir / "FINALIZED.json").read_text())
    assert fit["cutoff"] == "2026-01-01"
    assert all(pd.Timestamp(fit[key]["last_grace"]) < pd.Timestamp(fit["cutoff"])
               for key in ("RETURN", "HYBRID"))
    assert all(digest(model_dir / name) == h for name, h in audit["models"].items())
    schema = fit["prediction_feature_schema"]
    keys = ["signal_date", "ticker"]
    r = compact.loc[compact.eligible].sort_values(keys)
    h = hybrid.loc[hybrid[schema["HYBRID"]].notna().any(axis=1)].sort_values(keys)

    def matrix(data, cols):
        values = data[cols].to_numpy(float)
        return np.where(np.isfinite(values), values, np.nan)

    def booster(name, values):
        model = xgb.Booster(params={"nthread": 1})
        model.load_model(model_dir / f"{name}.ubj")
        return model.predict(values).astype(float)

    rx = xgb.DMatrix(matrix(r, schema["RETURN"]), nthread=1)
    rp = r[keys].copy()
    rp["RETURN_RAW"] = np.mean([booster(f"RETURN_{seed}", rx) for seed in (101, 202, 303)], axis=0)
    rp["RETURN"] = rp.groupby("signal_date").RETURN_RAW.rank(pct=True)
    hx = joblib.load(model_dir / "IMPUTER.joblib").transform(matrix(h, schema["HYBRID"]))
    hd = xgb.DMatrix(hx, nthread=1)
    hp = h[keys].copy()
    for head in ("C21", "C42", "C63", "ORIGINAL_P15"):
        names = [f"{head}_ET_{seed}" for seed in (101, 211, 307)]
        hp[f"{head}_ET_RAW"] = np.mean([joblib.load(model_dir / f"{n}.joblib").predict(hx) for n in names], axis=0)
        hp[f"{head}_XGB_RAW"] = np.mean([booster(f"{head}_XGB_{seed}", hd) for seed in (101, 211, 307)], axis=0)
        for kind in ("ET", "XGB"):
            col = f"{head}_{kind}"
            hp[col] = hp.groupby("signal_date")[f"{col}_RAW"].rank(pct=True)
        hp[head] = .6 * hp[f"{head}_ET"] + .4 * hp[f"{head}_XGB"]
    return rp.merge(hp, on=keys, validate="one_to_one")


def fuse(u19, data, close, market="EU", benchmark=None):
    from paths19 import CTX

    sys.path.insert(0, str(CTX))
    import context_model as cm
    from core import benchmark_context, leadership
    from revalue_memory import revalue

    models = json.loads((u19 / "results/CONTEXT_FITS.json").read_text())
    frozen = next(x for x in models if x["candidate"] == "LOCAL" and x["year"] == 2026)
    assert pd.Timestamp(frozen["max_exit"]) < pd.Timestamp(frozen["cutoff"]) == pd.Timestamp("2026-01-01")
    if benchmark is None:
        benchmark = (1 + close.ffill(limit=3).pct_change(fill_method=None).median(axis=1).fillna(0)).cumprod()
    context = benchmark_context(benchmark)
    groups, betas = [], []
    previous = pd.Series(dtype=float)
    for day, frame in data.groupby("signal_date", sort=True):
        frame = frame.sort_values("ticker")
        z = frame[["C21", "C42", "C63"]].to_numpy()
        current = pd.Series(z @ cm.PRIOR, index=frame.ticker)
        ctx = context.loc[:day].iloc[-1]
        x = np.array([ctx.trend126, ctx.vol_ratio, leadership(current, previous)])
        groups.append(dict(date=day, z=z, anchor=frame.ORIGINAL_P15.to_numpy(), tickers=frame.ticker.tolist(),
                           return_rank=frame.RETURN.to_numpy()))
        betas.append(cm.predict_weights(frozen["model"], x))
        previous = current
    scores = []
    for group, smooth, weights in zip(groups, revalue(groups, betas), betas):
        ret = group["return_rank"]
        scores.append(pd.DataFrame(dict(market=market, signal_date=group["date"], ticker=group["tickers"],
                                        score=.475 * ret + .525 * smooth, return_rank=ret, hybrid_smooth=smooth,
                                        beta21=weights[0], beta42=weights[1], beta63=weights[2])))
    return pd.concat(scores, ignore_index=True), frozen


def parity(u19, legacy, predictions, scores):
    keys = ["signal_date", "ticker"]
    june = pd.Timestamp("2026-06-30")
    ref_models = pd.read_pickle(u19 / "results/fits/EU_2026/PREDICTIONS.pkl")
    old = ref_models.loc[ref_models.market.eq("EU") & ref_models.signal_date.eq(june)].sort_values(
        keys).reset_index(drop=True)
    new = predictions.loc[predictions.signal_date.eq(june)].sort_values(keys).reset_index(drop=True)
    pd.testing.assert_frame_equal(old[keys], new[keys])
    columns = ["RETURN", "C21", "C42", "C63", "ORIGINAL_P15"]
    differences = (old.select_dtypes("number") - new.select_dtypes("number")).abs().max()
    np.testing.assert_allclose(old[columns], new[columns], atol=1e-12, rtol=0)
    official = legacy.loc[legacy.market.eq("EU") & legacy.signal_date.eq(june)].sort_values(keys).reset_index(drop=True)
    generated = scores.loc[scores.signal_date.eq(june)].sort_values(keys).reset_index(drop=True)
    pd.testing.assert_frame_equal(official[keys], generated[keys])
    np.testing.assert_allclose(official.score, generated.score, atol=1e-12, rtol=0)
    old_order = official.sort_values(["score", "ticker"], ascending=[False, True]).ticker.to_list()
    new_order = generated.sort_values(["score", "ticker"], ascending=[False, True]).ticker.to_list()
    assert old_order == new_order
    return dict(june_rows=len(generated), june_max_score_error=float((official.score - generated.score).abs().max()),
                june_raw_max_error=float(differences.max()), june_top2=new_order[:2], june_full_rank_match=True)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--inputs", type=Path, required=True)
    cli.add_argument("--legacy", type=Path, default=Path("review_src/PERSEO_U40/inputs/LOCAL_SCORES.csv.gz"))
    cli.add_argument("--output", type=Path, default=HERE / "results")
    opts = cli.parse_args()
    root = opts.inputs.resolve()
    u19 = root / "u19"
    sys.path.insert(0, str(u19))
    cache = root / "rank_cache"
    cache.mkdir(exist_ok=True)
    compact, hybrid, close, bars = rebuild(root / "captures", u19, cache)
    predictions = predict(u19, compact, hybrid)
    scores, frozen = fuse(u19, predictions, close)
    legacy = pd.read_csv(opts.legacy, parse_dates=["signal_date"], float_precision="round_trip")
    qa = parity(u19, legacy, predictions, scores)
    cutoff = pd.Timestamp("2026-09-30")
    prefix = root / "rank_prefix"
    prefix.mkdir(exist_ok=True)
    a, b, c, _ = rebuild(root / "captures", u19, prefix, last_signal=cutoff)
    prefix_scores, _ = fuse(u19, predict(u19, a, b), c)
    expected = scores.loc[scores.signal_date.le(cutoff)].reset_index(drop=True)
    pd.testing.assert_frame_equal(expected, prefix_scores, check_exact=True)
    qa.update(prefix_rows=len(prefix_scores), prefix_last_signal=str(cutoff.date()),
              prefix_next_quotes_perturbed=True)
    dates = scores.loc[scores.signal_date >= pd.Timestamp("2026-06-30")].copy()
    dates["rank"] = dates.sort_values(["signal_date", "score", "ticker"], ascending=[True, False, True]).groupby(
        "signal_date").cumcount() + 1
    opts.output.mkdir(exist_ok=True, parents=True)
    dates.sort_values(["signal_date", "rank"]).to_csv(opts.output / "SCORES_LOCAL_EU.csv", index=False)
    pd.DataFrame(bars).to_csv(opts.output / "COPERTURA_BARRE_RANKING.csv", index=False)
    qa.update(status="PASS", fit_cutoff=frozen["cutoff"], fit_max_exit=frozen["max_exit"],
              counts={str(d.date()): int(n) for d, n in dates.groupby("signal_date").size().items()},
              archives={name: digest(archive(root / "captures", name)) for name in ARCHIVES})
    (opts.output / "QA_RANKING.json").write_text(json.dumps(qa, indent=2) + "\n")
    print(qa, flush=True)


if __name__ == "__main__":
    main()
