"""ET130 | L01 e L02. Avviare da research/perseo_20261124/et/."""
from pathlib import Path
import argparse
import hashlib
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "et126"))
from build import data, many, ID, M, key

LOCK = ROOT / "lock" / "dati.txt"
OUT = ROOT / "out"
METHODS = ["ref", "new", "simple"]


def forecasts():
    f = many("et119/out/forecast_*.gz")
    assert len(f) == 120814 and not f.duplicated(ID).any()
    assert not (f.hist100 & ~f.fresh).any()
    filters = f[ID + ["fresh", "ok"]].copy()
    filters["ref"] = f.ok
    filters["simple"] = f.ok & f.fresh
    filters["new"] = filters.simple | f.hist100
    assert not (filters.new & ~filters.fresh).any()

    families = []
    for market in M:
        d = data(market)
        names = pd.Index(d["names"])
        dates = pd.DatetimeIndex(d["dates"])
        for date, g in f[f.market == market].groupby("date"):
            k = dates.get_loc(date)
            assert k >= 127 and dates[k - 1] < pd.Timestamp(date)
            j = names.get_indexer(g.ticker)
            assert j.min() >= 0 and len(j) == len(names)
            h = d["close"][k - 127:k, j]
            active = np.isfinite(h) & (h > 0)
            np.testing.assert_array_equal(g.fresh, active[-1])
            np.testing.assert_array_equal(g.hist100, active[-1] & ((active[1:] & active[:-1]).sum(0) >= 100))
            # Universo di famiglie ET126 invariato, indipendente dal filtro L01.
            z = g[g.hist100 & g.same_family].sort_values("ticker")
            jj = names.get_indexer(z.ticker)
            a = d["close"][k - 64:k, jj]
            good = np.isfinite(a) & (a > 0)
            ret = np.divide(a[1:], a[:-1], where=good[1:] & good[:-1],
                            out=np.full(a[1:].shape, np.nan)) - 1
            tick = z.ticker.to_numpy()
            reps = z.rep.to_numpy()
            for fam, ix in z.groupby("family_id").indices.items():
                n = len(ix)
                if n < 2:
                    continue
                default, = ix[reps[ix]]
                vals = ret[:, ix]
                vals = vals[np.isfinite(vals).all(1)]
                fallback = len(vals) < 42
                pick = default
                if not fallback:
                    distance = np.abs(vals[:, :, None] - vals[:, None, :]).sum(axis=(0, 2)) / (len(vals) * (n - 1))
                    ties = ix[np.isclose(distance, distance.min(), rtol=0, atol=1e-14)]
                    if default not in ties:
                        pick = ties[0]  # ordine alfabetico
                if n == 2:
                    assert pick == default
                for i in ix:
                    families.append((market, date, int(fam), n, len(vals), fallback,
                                     tick[i], i == default, i == pick, i == ix[0]))
    fam = pd.DataFrame(families, columns=key + ["family_id", "size", "history", "fallback", "ticker"] + METHODS)
    assert fam.groupby(key + ["family_id"])[METHODS].sum().eq(1).all().all()
    return filters, fam


def fingerprint(frames):
    lines = []
    for name, df in zip(["catalogo", "famiglie"], frames):
        h = hashlib.sha256(df.to_csv(index=False, lineterminator="\n").encode()).hexdigest()
        lines.append(f"{name} {len(df)} {h}")
    return "\n".join(lines) + "\n"


def evaluate(filters, fam):
    y = many("et119/out/outcome_*.gz")[ID + ["valid", "end", "complete"]]
    panel = filters.merge(y, on=ID, how="left", validate="1:1")
    assert len(panel) == len(y) and panel.complete.notna().all()
    assert panel.groupby(key).complete.nunique().eq(1).all()
    # Controllo indipendente della proxy ET119 su entrambe le aperture.
    panel = panel.loc[panel.complete].copy()
    for market in M:
        d = data(market)
        names, dates = pd.Index(d["names"]), pd.DatetimeIndex(d["dates"])
        for date, g in panel[panel.market == market].groupby("date"):
            end, = g.end.unique()
            i, j = dates.get_indexer([date, end])
            idx = names.get_indexer(g.ticker)
            assert 0 <= i < j and idx.min() >= 0
            op, vol = [d[v][[i, j]][:, idx] for v in ("open", "volume")]
            present = (np.isfinite(op) & np.isfinite(vol) & (op > 0) & (vol > 0)).all(axis=0)
            np.testing.assert_array_equal(present, g.valid)
            panel.loc[g.index[present], "ret"] = op[1, present] / op[0, present] - 1

    rows, catalog, tracking = [], [], []
    for (m, date), g in panel.groupby(key):
        month = date[:7]
        vals = dict(layer="L01", market=m, month=month, n=len(g))
        for method in METHODS:
            take = g[method]
            true = int((take & g.valid).sum())
            fp = int((take & ~g.valid).sum())
            fn = int((~take & g.valid).sum())
            assert true + fn == g.valid.sum() and true + fp == take.sum()
            err = (fp + fn) * 100 / len(g)
            vals[method] = err
            catalog.append(dict(market=m, month=month, model=method, n=len(g),
                                valid=int(g.valid.sum()), admitted=int(take.sum()),
                                stale=int((take & ~g.fresh).sum()), fp=fp, fn=fn,
                                changed=int((take != g.ref).sum()), err=err,
                                coverage=100 * true / g.valid.sum(),
                                no_prediction=int((take & ~g.ok).sum())))
        rows.append(vals)

    a = fam.merge(panel[ID + ["ret", "valid"]], on=ID, how="inner", validate="1:1")
    groups = a.groupby(key + ["family_id"])
    assert groups["size"].transform("size").eq(a["size"]).all()
    a["usable"] = groups.valid.transform("all")
    a["mae"] = 1e4 * np.abs(a.ret - groups.ret.transform("median"))
    for (m, date), g in a.groupby(key):
        month = date[:7]
        for kind, h in [("3+", g[g["size"] >= 3]), ("2", g[g["size"] == 2])]:
            if h.empty:
                continue
            h1 = h[h.usable]
            n = h1.family_id.nunique()
            obs = {method: h1.loc[h1[method], "mae"].mean() for method in METHODS}
            tracking.append(dict(market=m, month=month, group=kind, families=h.family_id.nunique(),
                                 usable=n, fallback=int((h1.ref & h1.fallback).sum()),
                                 changed=int((h1.new & ~h1.ref).sum()), **obs))
            if n and kind == "3+":
                rows.append(dict(layer="L02", market=m, month=month, n=n, **obs))
            elif n:
                np.testing.assert_allclose(obs["ref"], obs["simple"], atol=1e-9, rtol=0)
    OUT.mkdir(exist_ok=True)
    for name, records in [("dati", rows), ("dati_catalogo", catalog), ("dati_famiglie", tracking)]:
        table = pd.DataFrame(records)
        if name == "dati":
            assert not table.duplicated(["layer", "market", "month"]).any()
            assert np.isfinite(table[METHODS]).all().all()
            print(table.groupby(["layer", "market"]).agg({"month":"size","n":"sum", **dict.fromkeys(METHODS,"mean")}))
        table.to_csv(OUT / (name + ".csv"), index=False, float_format="%.15g")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    flags = p.add_mutually_exclusive_group(required=True)
    flags.add_argument("--lock", action="store_true")
    flags.add_argument("--score", action="store_true")
    args = p.parse_args()
    frames = forecasts()
    frozen = fingerprint(frames)
    if args.lock:
        LOCK.parent.mkdir(exist_ok=True)
        LOCK.write_text(frozen)
        print(frozen, end="")
    else:
        assert LOCK.read_text() == frozen
        evaluate(*frames)
