"""ET182. Eseguire con python -B et182/baskets.py dalla copia locale di Q.

Accesso = primo piano mensile P01 dal 2020 con almeno una chiusura Q
osservata prima del piano. Non si attende che il ticker diventi rappresentante
o superi i filtri di previsione. I forecast ET119 servono solo per la verifica.
I metadati U91/U92 sono quelli statici di Q, non versioni storiche certificate.
"""
from collections import defaultdict
from pathlib import Path
import runpy

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT / "inputs/Perseo_F29/frozen"
OUT = ROOT / "tmp"
metadata = runpy.run_path(str(FROZEN / "project/u92/bars.py"))["metadata"]
SEED = 20261221
MARKETS = ("USA", "EU", "TR")
SIZES = (40, 60, 80)
EXPECTED = {"USA": (76, 4408), "EU": (157, 8265), "TR": (1748, 71605)}


def prices(m):
    with np.load(FROZEN / "corrette" / f"{m}.npz") as f:
        days = pd.DatetimeIndex(f["dates"])
        names = pd.Index(f["names"], name="ticker")
        close = f["close"].astype(float)
    assert days.is_unique and days.is_monotonic_increasing and names.is_unique
    assert close.shape == (len(days), len(names))
    # Come prices() in et163/data163.py, sulla copia estratta. Anche solo_prezzo.
    # Per cautela non usare una rettifica prima del riscontro 'dopo'.
    patches = []
    for src in {"USA": [], "EU": ["d_variazioni"],
                "TR": ["d_variazioni", "d_ottobre_locale"]}[m]:
        a = pd.read_csv(ROOT / "prova/data" / (src + ".csv"),
                        usecols=["market", "ticker", "day", "dopo", "close"],
                        parse_dates=["day", "dopo"], float_precision="round_trip")
        for r in a[a.market == m].itertuples():
            assert r.day < r.dopo and r.close > 0
            patches.append((r.dopo, days.get_loc(r.day), names.get_loc(r.ticker), r.close))
    return days, names, close, sorted(patches)


def snapshots():
    # Una sola riga per famiglia e piano. Nessun punteggio direzionale.
    p = pd.read_csv(ROOT / "studio/risultati/p01_caratteristiche.csv.gz",
                    usecols=["market", "date", "prior", "ticker", "family", "cluster", "VOL"],
                    parse_dates=["date", "prior"])
    assert (p.prior < p.date).all() and p.VOL.between(-1, 1).all()
    assert not p.duplicated(["market", "date", "family"]).any()
    return p[p.date.dt.year >= 2020]


def proxies(window, new, reps):
    """Soli livelli di prezzo. Scarti in valuta dalla media mobile a 5 sedute.
    Per le famiglie assenti: dispersione relativa e cluster del rappresentante
    più correlato. Nessun riempimento di chiusure assenti, nessun rendimento.
    """
    ids = np.r_[reps, new]
    p = pd.DataFrame(window[:, ids])
    x = p - p.rolling(5, min_periods=3).mean()
    vol = x.std().div(p.mean()).where(x.count() >= 10)
    ref = np.sort(vol.iloc[:len(reps)].dropna().to_numpy())
    base = x.iloc[:, :len(reps)].to_numpy()
    for k, j in enumerate(new, len(reps)):
        if not np.isfinite(vol[k]) or not len(ref):
            continue
        pct = np.searchsorted(ref, vol[k], side="right") / len(ref)
        # Pearson solo sulle sedute comuni, centrate separatamente per coppia.
        y = x[k].to_numpy()[:, None]
        valid = np.isfinite(base) & np.isfinite(y)
        count = valid.sum(axis=0)
        def center(v):
            avg = np.where(valid, v, 0).sum(axis=0) / np.maximum(count, 1)
            return np.where(valid, v - avg, 0)
        a, b = center(base), center(y)
        denom = np.sqrt((a*a).sum(axis=0) * (b*b).sum(axis=0))
        rho = np.divide((a*b).sum(axis=0), denom, out=np.full_like(denom, -np.inf),
                        where=(count >= 10) & (denom > 0))
        best = int(rho.argmax())
        yield j, pct, best, rho[best], count[best]


def describe(cat, new, history, day, prior, panel):
    """Fotografia dei soli entranti del giorno, con ID cluster locali alla data."""
    window = history[-63:]
    panel = panel.sort_values("ticker").reset_index(drop=True)
    reps = cat.index.get_indexer(panel.ticker)
    assert (reps >= 0).all() and panel.prior.eq(prior).all()
    assert np.array_equal(cat.family.iloc[reps].values, panel.family.values)
    by_family = dict(zip(panel.family, panel.index))
    rows = {}
    pending = []
    for j in new:
        observed = np.flatnonzero(np.isfinite(history[:, j]))
        t = cat.index[j]
        r = dict(entry=day, prior=prior, history_n=len(observed),
                 n63=int(np.isfinite(window[:, j]).sum()), cluster="", cluster_src="missing",
                 cluster_ref="", rho=np.nan, common_n=0, vol_pct=np.nan, vol_src="missing")
        k = by_family.get(cat.family.iat[j])
        if k is None:
            pending.append(j)
        else:
            src = "P01" if panel.ticker.iat[k] == t else "P01_family"
            r.update(cluster=str(panel.cluster.iat[k]), cluster_ref=panel.ticker.iat[k],
                     cluster_src=src, vol_pct=(panel.VOL.iat[k]+1)/2, vol_src=src)
        rows[j] = r
    if pending:
        for j, pct, k, corr, n in proxies(window, pending, reps):
            rows[j].update(vol_pct=pct, vol_src="price_dispersion")
            if np.isfinite(corr):
                rows[j].update(rho=corr, common_n=n, cluster_ref=panel.ticker.iat[k])
                if corr >= .75:
                    rows[j].update(cluster=str(panel.cluster.iat[k]), cluster_src="price_corr")
    return rows


class Allocation:
    """Un gruppo casuale di 20 repliche per ciascuna delle cinque fasi.
    Il passo 2 distribuisce anche i prefissi incompleti con scarto massimo 1.
    Le fasi residue sono consumate in ordine, senza conoscere ingressi successivi.
    """
    def __init__(self, m, n):
        self.rng = np.random.default_rng([SEED, MARKETS.index(m)])
        self.mask = np.zeros((3, 100, n), dtype=bool)
        self.tallies = defaultdict(lambda: np.zeros((3, 100), dtype=np.int32))
        self.tail = []
        self.block = 0

    def draw(self, group, keys):
        # Tra 32 permutazioni scegli quella che riduce la somma ponderata dei
        # quadrati dei conteggi. A parità di quote contano solo i prodotti con
        # i conteggi pregressi: le intersezioni interne sono fisse per rotazione.
        base = np.tile(np.repeat(np.arange(5), 20), (32, 1))
        phase = self.rng.permuted(base, axis=1)
        cost = np.zeros(len(phase))
        options = []
        for pos, j in enumerate(group):
            pick = (phase[:, None, :] - 2*pos) % 5 < np.array([2, 3, 4])[:, None]
            load = sum(w * self.tallies[key] for key, w in keys[j])
            cost += np.einsum("ijk,jk->i", pick, load)
            options.append(pick)
        best = int(cost.argmin())
        self.block += 1
        return [(self.block, pos, opt[best]) for pos, opt in enumerate(options)]

    def assign(self, cat, rows):
        keys, sort_keys = {}, {}
        anchors = {}
        for j, r in rows.items():
            f = cat.family.iat[j]
            bucket = min(4, int(5*r["vol_pct"])) if np.isfinite(r["vol_pct"]) else -1
            r["vol_bucket"] = bucket
            density = int(np.searchsorted([10, 43, 58], r["n63"], side="right"))
            cl = r["cluster"]
            macro, area, sector = cat.macro.iat[j], cat.esposizione.iat[j], cat.gruppo.iat[j]
            # Ancorare la famiglia al primo ticker lessicografico DEL GIORNO.
            sort_keys[j] = (macro, area, sector, density, cl, bucket, f, cat.index[j])
            anchors[f] = min(anchors.get(f, j), j, key=lambda x: cat.index[x])
            keys[j] = [(("family", f), 12), (("macro", macro), 2), (("area", area), 2),
                       (("density", density), 2), (("vol", bucket), 1)]
            if sector:
                keys[j].append((("sector", sector), 4))
            if cl:
                keys[j].append((("cluster", r["entry"], cl), 4))

        order = sorted(rows, key=lambda j: (sort_keys[anchors[cat.family.iat[j]]], cat.index[j]))
        for start in range(0, len(order), 5):
            group = order[start:start+5]
            if len(group) == 5:
                slots = self.draw(group, keys)
            else:
                slots = []
                for j in group:
                    if not self.tail:
                        # Nessuna ipotesi sull'identità dei prossimi residui.
                        first, = self.draw([j], keys)
                        block, _, pick = first
                        # Ricostruire le cinque fasi dalla permutazione, inclusa
                        # la distinzione casuale fra i 40 posti iniziali.
                        phase = 4 - pick.astype(int).sum(axis=0)
                        both = self.rng.permutation(np.flatnonzero(pick[0]))
                        phase[both[:20]] = 0
                        self.tail = [(block, i, (phase - 2*i) % 5 < np.array([2, 3, 4])[:, None])
                                     for i in range(5)]
                    slots.append(self.tail.pop(0))
            for j, (block, pos, pick) in zip(group, slots, strict=True):
                self.mask[:, :, j] = pick
                rows[j].update(block=block, slot=pos)
                for key, _ in keys[j]:
                    self.tallies[key] += pick
        assert (np.ptp(self.mask.sum(axis=2), axis=1) <= 1).all()


def build(m, panel, inputs):
    days, names, raw, patches = inputs
    cat = metadata(m)
    assert cat.index.is_unique and set(cat.index) == set(names)
    cat = cat.loc[names, ["symbol", "macro", "esposizione", "gruppo", "family"]].fillna("")
    close = np.where(np.isfinite(raw) & (raw > 0), raw, np.nan)
    alloc = Allocation(m, len(names))
    records = {}
    seen = np.zeros(len(names), dtype=bool)
    cursor = 0
    for day, snapshot in panel.loc[panel.market == m].groupby("date", sort=True):
        i = days.get_loc(day)
        assert i > 0 and snapshot.prior.eq(days[i-1]).all()
        while cursor < len(patches) and patches[cursor][0] < day:
            _, row, col, value = patches[cursor]
            close[row, col] = value
            cursor += 1
        history = close[:i]
        new = np.flatnonzero(~seen & np.isfinite(history).any(axis=0))
        if not len(new):
            continue
        rows = describe(cat, new, history, day, days[i-1], snapshot)
        alloc.assign(cat, rows)
        seen[new] = True
        records.update(rows)

    # Completamento separato, non può influenzare una coorte storica.
    missing = {j: dict(entry=pd.NaT, prior=pd.NaT, history_n=0, n63=0, cluster="",
                       cluster_src="no_access", cluster_ref="", rho=np.nan, common_n=0,
                       vol_pct=np.nan, vol_src="no_access") for j in np.flatnonzero(~seen)}
    alloc.assign(cat, missing)
    records.update(missing)
    info = pd.DataFrame([records[j] for j in range(len(names))])
    s = pd.concat([cat.reset_index(), info], axis=1)
    s.insert(0, "col", np.arange(len(names)))
    s.insert(0, "market", m)
    mask = alloc.mask.reshape(300, len(names))
    assert mask.dtype == bool and (alloc.mask[:-1] <= alloc.mask[1:]).all()
    for pct, picks in zip(SIZES, alloc.mask):
        s[f"rep_{pct}"] = picks.sum(axis=0)
        assert s[f"rep_{pct}"].eq(pct).all() and len(np.unique(picks, axis=0)) == 100
    return mask, s


def forecasts():
    files = sorted((ROOT / "et119/out").glob("forecast*.csv.gz"))
    f = pd.concat([pd.read_csv(x, usecols=["market", "ticker", "date", "ok"],
                               parse_dates=["date"]) for x in files], ignore_index=True)
    assert f.ok.dtype == bool and not f.duplicated(["market", "date", "ticker"]).any()
    return f[f.ok & f.date.dt.year.between(2022, 2026)]


def check(m, mask, s, f):
    ok = f[f.market == m]
    assert (ok.ticker.nunique(), len(ok)) == EXPECTED[m] and ok.date.nunique() == 58
    names = pd.Index(s.ticker)
    assert ok.ticker.isin(names).all()
    s["p01_n"] = s.ticker.map(ok.groupby("ticker").size()).fillna(0).astype(int)
    s["first_ok"] = s.ticker.map(ok.groupby("ticker").date.min())
    active = s.p01_n > 0
    assert (s.loc[active, "entry"] <= s.loc[active, "first_ok"]).all()
    panels = [("Q", pd.NaT, np.arange(len(names))),
              ("P01_distinct", pd.NaT, np.flatnonzero(active))]
    panels.extend(("P01", day, names.get_indexer(part.ticker)) for day, part in ok.groupby("date"))
    for source, day, ids in panels:
        n = len(ids)
        fam, codes = np.unique(s.family.values[ids], return_inverse=True)
        for pct, picks in zip(SIZES, mask.reshape(3, 100, -1)):
            a = picks[:, ids]
            copies = a.sum(axis=0)
            counts = a.sum(axis=1)
            assert np.all(copies == pct) and counts.sum() == pct*n
            assert np.all(counts > 0)
            presence = np.zeros((len(fam), 100), bool)
            np.logical_or.at(presence, codes, a.T)
            family_n = presence.sum(axis=0)
            yield dict(market=m, scope=source, date=day, pct=pct, n=n,
                       covered=int((copies > 0).sum()), min_reps=copies.min(), max_reps=copies.max(),
                       mean_n=counts.mean(), min_n=counts.min(), max_n=counts.max(), sd_n=counts.std(),
                       mean_pct=counts.mean()*100/n, min_pct=counts.min()*100/n,
                       max_pct=counts.max()*100/n, max_abs_pp=np.abs(counts*100/n-pct).max(),
                       families=len(fam), min_families=family_n.min(), mean_families=family_n.mean(),
                       max_families=family_n.max(), distinct_masks=len(np.unique(a, axis=0)),
                       **{f"n_{i:03d}": v for i, v in enumerate(counts)})


def main():
    panel = snapshots()
    results = {m: build(m, panel, prices(m)) for m in MARKETS}
    f = forecasts()
    balance = pd.DataFrame([row for m, (mask, s) in results.items() for row in check(m, mask, s, f)])
    strata = pd.concat([s for mask, s in results.values()], ignore_index=True)
    OUT.mkdir(exist_ok=True)
    for m, (mask, _) in results.items():
        np.save(OUT / f"mask_{m}.npy", mask, allow_pickle=False)
    strata.to_csv(OUT / "strata.csv", index=False, float_format="%.12g")
    balance.to_csv(OUT / "balance.csv", index=False, float_format="%.12g")
    print(balance[balance.scope == "P01"].groupby(["market", "pct"]).agg(
        plans=("date", "size"), min_pct=("min_pct", "min"), max_pct=("max_pct", "max"),
        max_abs_pp=("max_abs_pp", "max"), distinct_min=("distinct_masks", "min")))


if __name__ == "__main__":
    main()
