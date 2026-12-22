"""F7 CAL_MEAN_DD0 sui panieri ET182. Eseguire con python -B et182/swap.py."""
import os
import sys
import warnings
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"
ROOT = Path(__file__).resolve().parents[1]
TMP = ROOT / "tmp"
F = ROOT / "inputs/Perseo_F29/frozen"
sys.path.insert(0, str(F))

import numpy as np
import pandas as pd
from regenerate_f7 import syn
from universe import cluster_sample

N = 301


def inputs(m, plans):
    p = plans.loc[(plans.market == m) & (plans.date < syn.END)].reset_index(drop=True)
    assert len(p) == dict(USA=83, EU=82, TR=106)[m]
    assert p.date.is_unique and p.date.is_monotonic_increasing and (p.known < p.date).all()
    with np.load(F / f"corrette/{m}.npz") as raw:
        names = pd.Index(raw["names"])
    mask = np.load(TMP / f"mask_{m}.npy", allow_pickle=False)
    assert mask.dtype == bool and mask.shape == (N-1, len(names)) and names.is_unique
    mask = np.vstack((np.ones(len(names), bool), mask))
    origin = np.column_stack([names.get_indexer(p[k]) for k in ("origin_a", "origin_b")])
    assert np.array_equal(origin < 0, p[["origin_a", "origin_b"]].isna().to_numpy())
    assert ((origin[:, 0] < 0) == (origin[:, 1] < 0)).all()
    available = (mask[:, origin.clip(min=0)] & (origin >= 0)).all(axis=2)
    base = pd.read_csv(F / f"plans/{m}_U109.csv", parse_dates=["date", "known"])
    base = base.set_index("date").loc[p.date].reset_index()
    assert base[["a", "b", "known"]].equals(
        p[["origin_a", "origin_b", "known"]].set_axis(["a", "b", "known"], axis=1))
    return SimpleNamespace(m=m, p=p, names=names, mask=mask, origin=origin, available=available,
                           trend=base.trend_riserva, status=np.full(available.shape, "NO_M6", object),
                           swaps=np.full((*available.shape, 2), -1, dtype=np.int64))


def proposals(s, forecasts):
    """Un vincitore DD0 per data e maschera, prima di calibrazione e veti."""
    events = pd.Index(s.p.date)
    out = []
    for day, g in forecasts[forecasts.market == s.m].groupby("date"):
        e = events.get_loc(day)
        base = set(s.names[s.origin[e]])
        assert len(base) == 2 and s.available[0, e]
        assert g.known.eq(s.p.known[e]).all() and (g.end > day).all()
        assert (g.base_a.isin(base) & g.base_b.isin(base) & g.base_a.ne(g.base_b)).all()
        # Le tre condizioni sono costanti sulla data, anche dopo il filtro.
        valid = g.active & g.pr.notna() & g.pd.notna()
        assert valid.nunique() == 1
        if not valid.all():
            s.status[:, e] = "INACTIVE_OR_NO_FORECAST"
            continue
        h = g[g.UNION & (g.a.isin(base) | g.b.isin(base)) &
              (g.anchor | g.pd.le(1e-12))].copy()
        assert h.anchor.sum() == 1 and (h.a != h.b).all()
        assert (h.anchor == (h.a.isin(base) & h.b.isin(base))).all()
        # Per una coppia ammessa, intersecare il precedente con il paniere
        # non cambia il costo: (coppia - precedente) contiene solo ammessi.
        prev = set(s.p.loc[e-1, ["origin_a", "origin_b"]].dropna()) if e else set()
        basecost = len(base - prev) * syn.COST
        h["cost"] = [len({a, b} - prev) * syn.COST - basecost for a, b in zip(h.a, h.b)]
        h["pred"] = h.pr - h.cost
        h = h.sort_values(["pred", "a", "b"], ascending=[False, True, True], kind="stable")
        a, b = s.names.get_indexer(h.a), s.names.get_indexer(h.b)
        assert min(a.min(), b.min()) >= 0
        ok = s.mask[:,e,a] & s.mask[:,e,b]
        assert ok[s.available[:, e]].any(axis=1).all()
        pick = ok.argmax(axis=1)
        use = s.available[:, e] & ~h.anchor.to_numpy()[pick] & (h.pred.to_numpy()[pick] > 1e-12)
        s.status[:, e] = np.where(s.available[:, e], "NO_GAIN", "ORIGIN_ABSENT")
        if not use.any():
            continue
        chosen = h.iloc[pick[use]].copy()
        chosen["replica"] = np.flatnonzero(use)
        chosen["event"] = e
        chosen["n_pool"] = ok[use].sum(axis=1)
        chosen["net"] = chosen.y - chosen.cost
        out.append(chosen[["market", "replica", "event", "date", "end", "a", "b",
                           "pred", "cost", "net", "n_pool"]])
    s.status[~s.available] = "ORIGIN_ABSENT"
    s.status[:, s.origin[:, 0] < 0] = "EMPTY"
    return pd.concat(out, ignore_index=True)


def calibrate(p):
    # Come synthesis.fit per MEAN: servono soltanto il bias e la quota
    # di successi con prior Beta(1,1). Anche i vincitori non eseguiti fanno storia.
    p = p.sort_values(["replica", "market", "date"]).reset_index(drop=True)
    p["month"] = p.date.dt.to_period("M")
    p["bias"] = p.net - p.pred
    p["win"] = (p.net > 0).astype(int)
    result = []
    for month, today in p.groupby("month"):
        past = p[p.end.lt(month.start_time) & p.net.notna()]
        pool = past.groupby("replica").agg(n_pool_train=("net", "size"), n_months=("month", "nunique"),
                                           last_maturity=("end", "max"), wins=("win", "sum"),
                                           pooled_bias=("bias", "mean"))
        local = past.groupby(["replica", "market"]).agg(n_local_train=("net", "size"),
                                                       local_wins=("win", "sum"), local_bias=("bias", "mean"))
        z = today.join(pool, on="replica").join(local, on=["replica", "market"])
        for key in ("n_pool_train", "n_local_train", "n_months"):
            z[key] = z[key].fillna(0).astype(int)
        eligible = (z.n_months >= 12) & (z.n_local_train >= 8)
        z["calibrated"] = eligible
        z["mean"] = (z.pred + .5 * (z.pooled_bias + z.local_bias)).where(eligible)
        z["prob"] = (.5 * ((1 + z.wins) / (2 + z.n_pool_train) +
                           (1 + z.local_wins) / (2 + z.n_local_train))).where(eligible)
        z["passed"] = eligible & z["mean"].gt(0) & z.prob.gt(.5)
        assert (z.last_maturity.isna() | z.last_maturity.lt(month.start_time)).all()
        result.append(z)
    return pd.concat(result).sort_index()


def check_reference(p, forecasts):
    """Controllo indipendente della selezione e della calibrazione, prima dei veti."""
    ref = syn.calibrate(syn.proposals(forecasts))
    cols = ["market", "date", "end", "a", "b", "cost", "pred", "net", "n_pool",
            "n_pool_train", "n_local_train", "n_months", "last_maturity", "calibrated", "mean", "prob"]
    pd.testing.assert_frame_equal(p.loc[p.replica == 0, cols].reset_index(drop=True),
                                  ref.loc[ref.kind == "DD0", cols].reset_index(drop=True),
                                  check_dtype=False, atol=1e-14, rtol=0)


def reserve_ranks(m, names):
    cols = ["date", "ticker", "eligible", "rank", "known", "score_date"]
    files = sorted((syn.P / "u76/results" / m).glob("CANDIDATI_[0-9][0-9][0-9][0-9].csv.gz"))
    r = pd.concat([pd.read_csv(f, usecols=cols, parse_dates=["date", "known", "score_date"])
                   for f in files], ignore_index=True)
    r = r[r.eligible & r.ticker.isin(names) & r["rank"].notna()]
    return {mo: g.sort_values("rank") for mo, g in r.groupby(r.date.dt.to_period("M"))}


def roster_inputs(k, close, volume, names, family):
    """F7 cluster_rosters: informazioni fino alla seduta precedente la formazione."""
    assert k >= 127
    prices = close[k-127:k]
    ret = np.diff(np.log(prices), axis=0)
    obs = np.isfinite(ret).sum(axis=0)
    ids = np.flatnonzero(np.isfinite(prices[-1]) & (obs >= 100))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        adv = np.nanmedian(volume[k-63:k, ids] * close[k-63:k, ids], axis=0)
    reps = pd.DataFrame(dict(idx=ids, ticker=names[ids], obs=obs[ids], adv=adv, family=family[ids]))
    return ret, reps.sort_values(["obs", "adv", "ticker"], ascending=[False, False, True])


def guard(s, p):
    """Controllo nativo dopo la scelta, senza ripescaggi."""
    s.status[p.replica, p.event] = np.where(p.calibrated, "CAL_REJECT", "TRAIN_SHORT")
    winners = p[p.passed]
    if winners.empty:
        return
    with np.load(F / f"corrette/{s.m}.npz") as raw:
        close, volume, days = raw["close"], raw["volume"], pd.DatetimeIndex(raw["dates"])
    bm = s.names.get_loc(syn.market.BM[s.m])
    family = syn.market.metadata(s.m).loc[s.names, "family"].to_numpy()
    assert pd.notna(family).all()
    orig = syn.rotations("selezione_regionale.csv", s.m)
    formation = {d.to_period("M"): d for d in orig.index}
    ranks = reserve_ranks(s.m, s.names)
    for month, group in winners.groupby("month"):
        day = formation[month]
        assert day <= group.date.min()
        ret, candidates = roster_inputs(days.get_loc(day), close, volume, s.names, family)
        pool = ranks[month]
        assert (pool[["known", "score_date"]].max(axis=1) < group.date.min()).all()
        order = s.names.get_indexer(pool.ticker)
        for rep, decisions in group.groupby("replica"):
            mask = s.mask[rep,decisions.event.iloc[0]]
            # Il benchmark resta nel calcolo dei cluster quale riferimento,
            # senza ammetterlo tra gli strumenti se manca nella maschera.
            eligible = candidates[mask[candidates.idx.to_numpy()]]
            reps = eligible.drop_duplicates("family").idx.to_numpy()
            union = np.unique(np.r_[reps, bm])
            roster = {}
            if bm in candidates.idx.values and len(np.unique(np.r_[eligible.idx, bm])) >= 8:
                pos, labels, _ = cluster_sample(ret[:, union], np.ones(len(union), bool))
                roster = dict(zip(union[pos], labels))
                if not mask[bm] or bm not in reps:
                    roster.pop(bm, None)
            top = set(pd.unique(family[order[mask[order]]])[:10])
            for r in decisions.itertuples():
                e = r.event
                a, b = s.names.get_indexer([r.a, r.b])
                u, v = s.origin[e]
                assert s.available[rep, e] and mask[a] and mask[b] and len({u, v} & {a, b}) == 1
                status = "ACCEPTED"
                if a not in roster or b not in roster:
                    status = "NATIVE_ROSTER"
                elif family[a] == family[b] or roster[a] == roster[b]:
                    status = "NATIVE_CLUSTER"
                elif pd.notna(s.trend[e]) and not (family[a] in top and family[b] in top):
                    k = days.get_loc(r.date)
                    h = pd.DataFrame(np.log(close[k-64:k, [a, b]])).diff().dropna()
                    if len(h) >= 45 and h[0].corr(h[1]) >= .8:
                        status = "RESERVE_VETO"
                if status == "ACCEPTED":
                    s.swaps[rep, e] = (a, b) if a == u or b == v else (b, a)
                s.status[rep, e] = status


def verify(s, swaps):
    assert swaps.shape == (N, len(s.p), 2) and swaps.dtype == np.int64
    used = s.status == "ACCEPTED"
    assert (swaps[~used] == -1).all() and (swaps[used] >= 0).all()
    i, e = np.where(used)
    assert s.available[i, e].all() and s.mask[i[:, None], swaps[i, e]].all()
    assert ((s.origin[e] == swaps[i, e]).sum(axis=1) == 1).all()
    assert (swaps[i, e, 0] != swaps[i, e, 1]).all()
    expected = np.full_like(swaps[0], -1)
    changed = s.p.changed.to_numpy()
    expected[changed] = np.column_stack([s.names.get_indexer(s.p.loc[changed, k]) for k in ("a", "b")])
    np.testing.assert_array_equal(swaps[0], expected)
    assert used[0].sum() == (4 if s.m == "TR" else 0)


def diagnostics(s, p):
    i, e = np.indices(s.status.shape).reshape(2, -1)
    rows = pd.DataFrame(dict(market=s.m, replica=i, event=e, date=s.p.date.to_numpy()[e],
                             origin_ok=s.available[i, e], status=s.status[i, e],
                             slot_a=s.swaps[i, e, 0], slot_b=s.swaps[i, e, 1]))
    detail = ["replica", "event", "a", "b", "n_pool", "pred", "cost", "n_pool_train",
              "n_local_train", "n_months", "last_maturity", "calibrated", "mean", "prob", "passed"]
    return rows.merge(p[detail], on=["replica", "event"], how="left", validate="1:1")


def main():
    plans = pd.read_csv(ROOT / "et12/dati/piani.csv", parse_dates=["date", "known"])
    markets = [inputs(m, plans) for m in syn.M]
    forecasts = syn.source()
    p = calibrate(pd.concat([proposals(s, forecasts) for s in markets], ignore_index=True))
    check_reference(p, forecasts)
    reports = []
    for s in markets:
        local = p[p.market == s.m]
        guard(s, local)
        verify(s, s.swaps)
        reports.append(diagnostics(s, local))
        print(s.m, s.swaps.shape, "controllo", (s.swaps[0, :, 0] >= 0).sum(),
              "repliche", (s.swaps[1:, :, 0] >= 0).sum(), flush=True)
    for s in markets:
        path = TMP / f"swap_{s.m}.npy"
        np.save(path, s.swaps, allow_pickle=False)
        verify(s, np.load(path, allow_pickle=False))
    report = pd.concat(reports, ignore_index=True)
    report.to_csv(TMP / "checkswap.csv", index=False, float_format="%.17g")
    print(pd.crosstab(report.status, report.market))


if __name__ == "__main__":
    main()
