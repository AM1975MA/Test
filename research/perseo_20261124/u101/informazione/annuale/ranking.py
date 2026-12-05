"""Calendar-year walk-forward audit of the frozen U101 cluster confirmation."""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from verifica import BASE, END, KEY, MODELS, load_market, pairs, phase, predict

FULL = MODELS["concordanza"]
MODELS_USED = ["base", "concordanza", "u100"]
START = pd.Timestamp("2020-01-01")
START_TEST = pd.Timestamp("2024-01-01")
Y2025 = pd.Timestamp("2025-01-01")
Y2026 = pd.Timestamp("2026-01-01")


def peer_medians(x, good):
    """Median of valid other representatives; require two even when self is missing."""
    n = good.sum()
    result = np.full(len(x), np.nan)
    if n < 2:
        return result
    ids = np.flatnonzero(good)
    ids = ids[np.argsort(x[ids], kind="stable")]
    ordered = x[ids]
    result[~good] = np.median(ordered)
    if n >= 3:
        rank = np.arange(n)
        left, right = (n-2)//2, (n-1)//2
        result[ids] = (ordered[left+(rank <= left)] + ordered[right+(rank <= right)])/2
    return result


def all_candidates(project, cache, warm, market):
    from bars import metadata
    family = metadata(market).family
    inputs = [warm/market/"pre2020.csv.gz", *sorted((project/"u100/risultati").glob(f"punteggi_{market}_*.csv.gz"))]
    roster = pd.concat([pd.read_csv(p, usecols=KEY+["cluster", "fine", "neutra", "esito"],
                                    parse_dates=["origine", "fine"]) for p in inputs], ignore_index=True)
    with np.load(cache/f"{market}.npz") as f:
        dates, names = pd.DatetimeIndex(f["dates"]), pd.Index(f["names"])
        log, opens = np.log(f["close"]), f["open"]
    rows = []
    for day, frame in roster.groupby("origine"):
        g = frame.copy().reset_index(drop=True)
        ids = names.get_indexer(g.ticker)
        families = family.reindex(g.ticker)
        assert ids.min() >= 0 and families.notna().all() and families.is_unique
        t = dates.get_loc(day)-1
        assert t >= 21 and dates[t] < day
        window = log[t-21:t+1, ids]
        good = np.isfinite(window).all(axis=0)
        first, last = window[-6]-window[0], window[-1]-window[-6]
        total = window[-1]-window[0]
        g["proprio21"], g["fase_ticker"] = total, phase(last, first)
        g[["cluster21", "fase_cluster", "mercato21", "fase_mercato"]] = np.nan
        for c, ix in g.groupby("cluster").indices.items():
            ok = good[ix]
            g.loc[ix, "cluster21"] = peer_medians(total[ix], ok)
            g.loc[ix, "fase_cluster"] = phase(peer_medians(last[ix], ok), peer_medians(first[ix], ok))
            other = good & g.cluster.ne(c).to_numpy()
            if other.sum() >= 2:
                g.loc[ix, "mercato21"] = np.median(total[other])
                g.loc[ix, "fase_mercato"] = phase(np.median(last[other]), np.median(first[other]))
        g["accordo"] = np.sign(g.proprio21)*np.sign(g.cluster21)
        g["accordo_fase"] = np.sign(g.fase_ticker)*np.sign(g.fase_cluster)
        g["decile"] = False
        winners = g.sort_values(["neutra", "ticker"], ascending=[False, True]).head((len(g)+9)//10).index
        g.loc[winners, "decile"] = True
        end = g.fine.iloc[0]
        if pd.notna(end):
            assert end > day and g.fine.eq(end).all()
            realised = opens[dates.get_loc(end), ids]/opens[t+1, ids]-1
            np.testing.assert_allclose(realised, g.esito, rtol=2e-10, atol=1e-13)
            g["rendimento"] = realised
        else:
            g["rendimento"] = np.nan
        rows.append(g)
    return pd.concat(rows, ignore_index=True)


def covered_and_ranked(df):
    valid = df.dropna(subset=FULL).copy()
    groups = valid.groupby("origine").rendimento
    count = groups.transform("count")
    valid["rango"] = ((groups.rank()-1)/(count-1)).where(count >= 2)
    return valid


def train_before(mature, day):
    train = mature[mature.fine < day]
    recent = train[train.origine >= START]
    count = recent.origine.nunique()
    if count >= 12:
        return recent
    older = train[train.origine < START]
    fill = np.sort(older.origine.unique())[-(12-count):]
    return pd.concat([older[older.origine.isin(fill)], recent], ignore_index=True)


def evaluate(scope, clean_2025=False):
    valid = covered_and_ranked(scope)
    mature = valid.dropna(subset=["rango", "fine"])
    if clean_2025:
        mature = mature[(mature.fine < Y2025) | (mature.origine >= Y2026)]
    rows = []
    months = scope[(scope.origine >= START) & (scope.fine <= END)]
    for day, g in months.groupby("origine"):
        if clean_2025 and (day < START_TEST or day.year == 2025):
            continue
        train = train_before(mature, day)
        seen = train.origine.nunique()
        any_signal = g[FULL].notna().all(axis=1).to_numpy()
        obs = g.rendimento.notna().to_numpy()
        row = dict(origine=day, fine=g.fine.iloc[0], addestramento=seen,
                   mesi_pre2020=train.loc[train.origine < START, "origine"].nunique(),
                   candidati=len(g), esiti=obs.sum(), coperti=any_signal.sum(),
                   esiti_coperti=(obs & any_signal).sum())
        if seen >= 12:
            assert train.fine.max() < day
            if clean_2025:
                assert not ((train.origine < Y2026) & (train.fine >= Y2025)).any()
            # With no usable cluster keep the very same base score in both rankings.
            # A missing individual/market control takes its training mean (zero standardized value).
            x = g.copy()
            if x[BASE].isna().any().any():
                w = 1 / train.groupby("origine").ticker.transform("size").to_numpy(dtype=float)
                x[BASE] = x[BASE].fillna(pd.Series(np.average(train[BASE], weights=w, axis=0), index=BASE))
            base = predict(train, x, BASE, "rango")
            aug = base.copy()
            if any_signal.any():
                aug[any_signal] = predict(train, x[any_signal], FULL, "rango")
            assert np.array_equal(base[~any_signal], aug[~any_signal])
            for group, mask in [("intero", obs), ("coperti", obs & any_signal)]:
                y = g.loc[mask, "rendimento"].to_numpy()
                for model, pred in [("base", base), ("concordanza", aug), ("u100", g.neutra.to_numpy())]:
                    row[group+"_"+model] = pairs(pred[mask], y)
        rows.append(row)
    return pd.DataFrame(rows)


def intervals(frame):
    """Resample monthly stretches separately across the 2025 gap, preserving missing months."""
    frame = frame.sort_values("origine")
    a, b = frame["concordanza"].to_numpy(), frame["base"].to_numpy()
    valid = np.isfinite(a) & np.isfinite(b)
    if not valid.any():
        return dict(mesi=0, base=np.nan, concordanza=np.nan, u100=np.nan,
                    delta=np.nan, inf95=np.nan, sup95=np.nan)
    months = frame.origine.dt.to_period("M").astype("int64").to_numpy()
    runs = np.split(np.arange(len(months)), np.flatnonzero(np.diff(months) != 1)+1)
    rng = np.random.default_rng(10141)
    draws = []
    for run in runs:
        n = len(run)
        index = (rng.integers(0, n, size=(10000, (n+2)//3, 1)) + np.arange(3)) % n
        draws.append((a-b)[run][index.reshape(10000, -1)[:, :n]])
    samples = np.column_stack(draws)
    counts = np.isfinite(samples).sum(axis=1)
    boot = np.nansum(samples, axis=1)[counts>0]/counts[counts>0]
    return dict(mesi=int(valid.sum()), base=b[valid].mean(), concordanza=a[valid].mean(),
                u100=frame.loc[valid,"u100"].mean(), delta=(a[valid]-b[valid]).mean(),
                inf95=np.quantile(boot,.025), sup95=np.quantile(boot,.975))


def compare_with_archive(monthly, archive, market):
    original = pd.read_csv(archive/"mesi.csv", parse_dates=["origine"]).query("mercato == @market")
    for model in MODELS_USED:
        old = original[original.modello.eq(model)].set_index("origine").coppie.sort_index()
        current = monthly[monthly.origine >= START_TEST].set_index("origine")["coperti_"+model].sort_index()
        pd.testing.assert_index_equal(old.index, current.index)
        np.testing.assert_allclose(current, old, rtol=0, atol=6e-9, equal_nan=True)


def main(project, cache, warm, out):
    out.mkdir(exist_ok=True, parents=True)
    sys.path.insert(0, str(project/"u92"))
    monthly, reports = [], []
    for market in ["EU", "USA", "TR"]:
        basket = all_candidates(project, cache, warm, market)
        archived = load_market(project, cache, market)
        # Compare reconstructed inputs against U101 on every overlapping candidate and month.
        decile = basket[basket.decile]
        a = decile[decile.origine >= START].set_index(KEY).sort_index()
        b = archived.set_index(KEY).sort_index()
        pd.testing.assert_index_equal(a.index,b.index)
        for col in FULL + ["rendimento"]:
            np.testing.assert_allclose(a[col], b[col], rtol=1e-9, atol=1e-12, equal_nan=True)
        decile = pd.concat([decile[decile.origine < START], archived], ignore_index=True)
        for cohort, data in [("decile",decile),("paniere",basket)]:
            for strict in ([False,True] if market=="USA" else [False]):
                scored = evaluate(data, clean_2025=strict)
                if not strict:
                    # Restrict the input panel to fully matured intervals, then repeat the fits.
                    cutoff = pd.Timestamp("2022-07-15")
                    prefix = data[data.origine <= cutoff].copy()
                    prefix.loc[prefix.fine > cutoff, ["fine", "rendimento"]] = [pd.NaT, np.nan]
                    early = evaluate(prefix).reset_index(drop=True)
                    expected = scored[scored.fine <= cutoff].reset_index(drop=True)
                    pd.testing.assert_frame_equal(early, expected, check_exact=True)
                if cohort=="decile" and not strict:
                    compare_with_archive(scored, HERE.parent, market)
                for label in (["coperti"] if cohort=="decile" else ["intero","coperti"]):
                    cols = {label+"_"+k:k for k in MODELS_USED}
                    scores = scored.drop(columns=[c for c in scored if c.startswith(("intero_","coperti_")) and c not in cols]).rename(columns=cols)
                    scores = scores.assign(mercato=market, campione=cohort+"_"+label, senza_etichette_2025=strict)
                    monthly.append(scores)
                    periods = {"verifica_senza_2025": (scores.origine >= START_TEST) & (scores.origine.dt.year!=2025)}
                    if market == "USA":
                        periods["verifica_intervalli_fuori_2025"] = periods["verifica_senza_2025"] & ((scores.fine < Y2025) | (scores.origine >= Y2026))
                    if not strict:
                        periods.update({str(year): scores.origine.dt.year.eq(year) for year in range(2020,2027)})
                        periods["verifica"] = scores.origine>=START_TEST
                        periods["intero_senza_2025"] = scores.origine.dt.year!=2025
                        periods["intero"] = scores.origine>=START
                    for period, mask in periods.items():
                        group = scores[mask]
                        result = intervals(group)
                        reports.append(dict(mercato=market,campione=cohort+"_"+label,
                                            senza_etichette_2025=strict,periodo=period,**result))
    pd.concat(monthly).to_csv(out/"mesi.csv",index=False,float_format="%.12g")
    pd.DataFrame(reports).to_csv(out/"risultati.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ["project", "cache", "warm", "out"]:
        p.add_argument(arg, type=Path)
    opt=p.parse_args()
    main(opt.project,opt.cache,opt.warm,opt.out)
