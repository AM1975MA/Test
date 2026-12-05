"""Incremental information on the same top-decile U101 candidates. No portfolio simulation."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd


BASE = ["neutra", "proprio21", "fase_ticker", "mercato21", "fase_mercato"]
TREND = BASE + ["cluster21"]
PHASE = TREND + ["fase_cluster"]
MODELS = {"base": BASE, "trend": TREND, "fase": PHASE,
          "concordanza": PHASE + ["accordo", "accordo_fase"]}
KEY = ["origine", "ticker"]
START = pd.Timestamp("2024-01-01")
END = pd.Timestamp("2026-11-02")


def phase(last5, first16):
    return last5 - 5 / 16 * first16


def load_market(project, cache, market):
    folder = project / "u101/risultati/ticker"
    signals = pd.read_csv(folder / f"{market}_segnali.csv.gz",
                          usecols=KEY + ["conosciuto", "proprio21", "mercato21", "cluster21",
                                         "ultimo5", "primo16", "cluster", "pari"])
    outcomes = pd.read_csv(folder / f"{market}_esiti.csv.gz", usecols=KEY + ["fine", "rendimento"])
    scores = pd.concat([pd.read_csv(f, usecols=KEY + ["neutra", "cluster"]) for f in
                        sorted((project / "u100/risultati").glob(f"punteggi_{market}_*.csv.gz"))])
    df = signals.merge(scores, on=KEY + ["cluster"], validate="one_to_one")
    df = df.merge(outcomes, on=KEY, validate="one_to_one")
    assert len(df) == len(signals) == len(outcomes)
    with np.load(cache / f"{market}.npz") as bars:
        log = np.log(bars["close"])
        names, dates = pd.Index(bars["names"]), pd.DatetimeIndex(bars["dates"])

    groups = scores.groupby("origine")
    frames = []
    for day, frame in df.groupby("origine"):
        frame = frame.copy()
        roster = groups.get_group(day)
        ordered = roster.sort_values(["neutra", "ticker"], ascending=[False, True])
        assert set(ordered.head((len(ordered) + 9) // 10).ticker) == set(frame.ticker)
        t = dates.get_loc(pd.Timestamp(day)) - 1
        assert t >= 21 and (pd.to_datetime(frame.conosciuto) == dates[t]).all()
        ids = names.get_indexer(roster.ticker)
        picks = names.get_indexer(frame.ticker)
        assert ids.min() >= 0 and picks.min() >= 0
        # The market control always excludes the candidate's cluster.
        window = log[t-21:t+1, ids]
        good = np.isfinite(window).all(axis=0)
        first, last = window[-6]-window[0], window[-1]-window[-6]
        frame["fase_ticker"] = phase(log[t, picks]-log[t-5, picks], log[t-5, picks]-log[t-21, picks])
        check_own = log[t, picks]-log[t-21, picks]
        np.testing.assert_allclose(frame.proprio21, check_own, atol=1e-12)
        for cluster, selected in frame.groupby("cluster"):
            others = good & roster.cluster.ne(cluster).to_numpy()
            if others.sum() < 2:
                frame.loc[selected.index, "fase_mercato"] = np.nan
                continue
            np.testing.assert_allclose(selected.mercato21, np.median((first+last)[others]), atol=1e-12)
            frame.loc[selected.index, "fase_mercato"] = phase(np.median(last[others]), np.median(first[others]))
        frames.append(frame)
    df = pd.concat(frames, ignore_index=True)
    for col in ["origine", "fine"]:
        df[col] = pd.to_datetime(df[col])
    df["fase_cluster"] = phase(df.ultimo5, df.primo16)
    # Continuous inputs capture strength. These two inputs distinguish aligned paths.
    df["accordo"] = np.sign(df.proprio21) * np.sign(df.cluster21)
    df["accordo_fase"] = np.sign(df.fase_ticker) * np.sign(df.fase_cluster)
    assert (df.cluster21.notna() == (df.pari >= 2)).all()
    return df


def predict(train, test, features, target):
    mature = train.dropna(subset=[target])
    assert mature.origine.nunique() >= 12
    x = mature[features].to_numpy()
    y = mature[target].to_numpy()
    w = 1 / mature.groupby("origine").ticker.transform("size").to_numpy(dtype=float)
    w /= w.sum()
    mu = w @ x
    std = np.sqrt(w @ (x - mu)**2)
    std[std < 1e-10] = 1
    x = (x - mu) / std
    average = w @ y
    coef = np.linalg.solve((x.T * w) @ x + .1 * np.eye(len(features)), x.T @ (w * (y - average)))
    out = average + ((test[features].to_numpy() - mu) / std) @ coef
    return np.clip(out, 0, 1) if target == "rialzo" else out


def forecast(df):
    valid = df.dropna(subset=MODELS["concordanza"]).copy()
    valid["rialzo"] = (valid.rendimento > 0).astype(float).where(valid.rendimento.notna())
    # Rank labels are outcomes used only once their next opening is in the past.
    groups = valid.groupby("origine").rendimento
    n = groups.transform("count")
    valid["rango"] = ((groups.rank() - 1) / (n - 1)).where(n >= 2)
    rows = []
    for day, g in valid[valid.origine >= START].groupby("origine"):
        mature = valid[valid.fine < day]
        assert mature.fine.max() < day
        predictions = g[KEY + ["fine", "rendimento", "rialzo"]].copy()
        predictions["u100_rango"] = g.neutra
        for model, features in MODELS.items():
            for target in ["rialzo", "rango"]:
                predictions[f"{model}_{target}"] = predict(mature, g, features, target)
        rows.append(predictions)
    return pd.concat(rows, ignore_index=True)


def pairs(score, outcome):
    if len(score) < 2 or np.all(outcome == outcome[0]):
        return np.nan
    # Tau-a on pairs with unequal realised returns, half credit for tied predictions.
    i, j = np.triu_indices(len(score), 1)
    keep = outcome[i] != outcome[j]
    return (1 + np.mean(np.sign(score[i]-score[j])[keep] * np.sign(outcome[i]-outcome[j])[keep])) / 2


def evaluate(predictions, dates):
    monthly = []
    for day in dates:
        group = predictions[predictions.origine == day].dropna(subset=["rendimento"])
        for model in ["u100", *MODELS]:
            error = np.nan if model == "u100" else ((group[f"{model}_rialzo"] - group.rialzo)**2).mean()
            monthly.append(dict(origine=day, modello=model, n=len(group), brier=error,
                                coppie=pairs(group[f"{model}_rango"].to_numpy(), group.rendimento.to_numpy())))
    return pd.DataFrame(monthly)


def contrast(monthly):
    dates = sorted(monthly.origine.unique())
    rng = np.random.default_rng(10141)
    n = len(dates)
    idx = (rng.integers(0, n, (10000, (n+2)//3, 1)) + np.arange(3)) % n
    idx = idx.reshape(10000, -1)[:, :n]
    results = []
    for metric in ["brier", "coppie"]:
        wide = monthly.pivot(index="origine", columns="modello", values=metric).sort_index()
        comparisons = [("trend", "base"), ("fase", "trend"), ("concordanza", "fase"),
                       ("fase", "base"), ("concordanza", "base")]
        if metric == "coppie":
            comparisons += [("base", "u100"), ("concordanza", "u100")]
        for model, ref in comparisons:
            a, b = wide[model].to_numpy(), wide[ref].to_numpy()
            assert np.array_equal(np.isnan(a), np.isnan(b))
            # Positive always denotes improvement. For Brier use relative error reduction.
            def difference(x, y, axis=None):
                m, k = np.nanmean(x, axis=axis), np.nanmean(y, axis=axis)
                return (1 - m/k) if metric == "brier" else (m-k)
            obs = difference(a, b)
            lo, hi = np.nanquantile(difference(a[idx], b[idx], axis=1), [.025, .975])
            results.append([metric, model, ref, np.isfinite(a).sum(), np.nanmean(b), np.nanmean(a), obs, lo, hi])
    return pd.DataFrame(results, columns="metrica modello confronto mesi base valore vantaggio inf95 sup95".split())


def run(project, cache, out):
    out.mkdir(exist_ok=True, parents=True)
    sums, months, coverage = [], [], []
    for market in ["EU", "USA", "TR"]:
        df = load_market(project, cache, market)
        pred = forecast(df)
        # Recompute after discarding all future records and censoring immature labels.
        cutoff = pd.Timestamp("2025-06-30")
        prefix = df[df.origine <= cutoff].copy()
        prefix.loc[prefix.fine > cutoff, ["rendimento", "fine"]] = [np.nan, pd.NaT]
        check = forecast(prefix)
        cols = KEY + [f"{m}_{t}" for m in MODELS for t in ["rialzo", "rango"]]
        pd.testing.assert_frame_equal(check[cols].reset_index(drop=True),
                                     pred.loc[pred.origine <= cutoff, cols].reset_index(drop=True), check_exact=True)
        sample = df[(df.origine >= START) & (df.fine <= END)]
        eligible = pred[pred.fine <= END]
        monthly = evaluate(eligible, sorted(sample.origine.unique()))
        coverage.append([market, len(sample), len(eligible), eligible.rendimento.count(),
                         sample.origine.nunique(), len(check), len(sample[sample.cluster21.notna()])])
        sums.append(contrast(monthly).assign(mercato=market))
        months.append(monthly.assign(mercato=market))
    pd.concat(sums).to_csv(out/"confronti.csv", index=False, float_format="%.8g")
    pd.concat(months).to_csv(out/"mesi.csv", index=False, float_format="%.8g")
    pd.DataFrame(coverage, columns="mercato candidati completi valutabili mesi previsioni_prefisso con_cluster".split()
                 ).to_csv(out/"copertura.csv", index=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("project", type=Path)
    p.add_argument("cache", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    run(args.project, args.cache, args.out)
