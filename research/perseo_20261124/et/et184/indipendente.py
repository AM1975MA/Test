"""Audit locale ET184. Eseguire con python -B tmp184/indipendente.py.
Solo lettura, risultati su stdout. Richiede NumPy e le matrici della replica.
Nessun import dai motori. Rendimenti in frazioni salvo se indicato 'pp' o '%'.
"""
from pathlib import Path
import csv
import gzip
import hashlib
import json
import os
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "et184" / "out"
CACHE = HERE.parent / "tmp"
S = json.loads((OUT / "schema.json").read_text())
NAMES = list(S["models"])
CORE = ["F7", "UNICA", "E14", "E0013", "E0414", "E14+C", "E0013+C", "E0414+C"]
CORE += [x + str(f) + str(c) for x in "ABDS" for f in (0, 1) for c in (0, 1)]
REG = ["USA", "EU", "TR"]
SC = ["base", "cost", "lag", "joint"]
AREAS = ("TUTTI", "TR")
U = NAMES.index("UNICA")
B, T, H = 4000, 58, 6
DATES = np.array([S["dates"][m] for m in REG], dtype="datetime64[D]")
DAYS = (DATES - DATES[:, :1]).astype(int)
YEAR = DAYS[0, -1] / 365.2425
CAL = DATES[0, :-1].astype("datetime64[M]")
TRAIN = np.array([r for r in range(1, 301) if (r-1) % 100 < 70])
VALID = np.setdiff1d(np.arange(1, 301), TRAIN)
EPS = 1e-10
assert __debug__ and S["main"] == CORE == NAMES[:24] and len(NAMES) == 190
assert len({json.dumps(x, sort_keys=True) for x in S["models"].values()}) == 190
assert S["markets"] == REG and S["scenarios"] == SC
assert S["metrics"] == "cagr dd orders stops fees turnover reentry nav0 nav1".split()
assert (DATES[:, 0] == np.datetime64("2022-01-03")).all() and (DAYS[:, -1] == 1764).all()
assert (DATES.astype("datetime64[M]") == np.datetime64("2022-01") + np.arange(59)).all()
assert (DAYS[:, [22, 34, 46, 58]] == DAYS[0, [22, 34, 46, 58]]).all()


def records(file):
    opener = gzip.open if file.endswith(".gz") else open
    with opener(OUT / file, "rt", encoding="utf-8", newline="") as src:
        yield from csv.DictReader(src)


def compare(file, expected, keys, fields, keep=lambda r: True):
    """Controllo anche copertura, duplicati e campi vuoti."""
    seen, err = set(), 0.
    for row in records(file):
        if not keep(row):
            continue
        key = tuple(row[k] for k in keys.split())
        assert key in expected and key not in seen, (file, key)
        seen.add(key)
        for k, x in zip(fields.split(), expected[key], strict=True):
            if isinstance(x, str):
                assert row[k] == x, (file, key, k, row[k], x)
            elif np.isnan(x):
                assert row[k] == "", (file, key, k, row[k])
            else:
                e = abs(float(row[k]) - x)
                assert e < EPS, (file, key, k, row[k], x)
                err = max(err, e)
    assert seen == expected.keys(), (file, expected.keys() - seen)
    print(f"{file}  righe {len(seen)}  scarto massimo {err:.3g}")


def load(stage, ids):
    path = HERE / (stage + ".npy")
    with path.open("rb") as f:
        print(stage, "SHA256", hashlib.file_digest(f, "sha256").hexdigest())
    z = np.load(path, mmap_mode="r", allow_pickle=False)
    assert z.shape == (len(ids), 3, 190, 4, 67)
    with np.load(HERE / f"segnali_{stage}.npz") as aux:
        assert np.array_equal(aux["r"], ids)
    z = z[ids != 0] if stage == "valid" else z
    assert np.isfinite(z).all() and (z[..., 7:9] > 0).all()
    from_nav = (z[..., 8] / z[..., 7]) ** (1 / YEAR) - 1
    from_logs = np.expm1(z[..., 9:].sum(-1) / YEAR)
    e = max(np.max(abs(from_nav - a)) for a in (z[..., 0], from_logs))
    print("CAGR NAV/log/registrato", from_nav.size, "errore max", e)
    assert e < 1e-12
    return z, from_nav


def selection():
    z, nav = load("train", TRAIN)
    # P90 della perdita positiva per area e scenario, non P90 degli scarti.
    p90 = np.quantile(z[..., 1], .9, axis=0)
    risk = (p90 - p90[:, U:U+1]).max(axis=(0, 2))
    pool = np.flatnonzero(risk <= .01 + 1e-11)
    print("Ammessi al filtro P90 (pp)", [(NAMES[i], 100*risk[i]) for i in pool])
    scores, lock = {}, {}
    for group, markets in [("TUTTI", [0, 1, 2]), ("ESTERI", [0, 1]), ("TR", [2])]:
        log = z[:, markets, :, 0, 9:].reshape(-1, 190, T)
        # Ricalcolo separato di ciascuna finestra, poi mediana dei panieri.
        windows = np.array([np.median(np.expm1(log[..., j:j+12].sum(-1)), axis=0)
                            for j in range(T - 11)])
        for end in (22, 34, 46, T):
            cut = windows[:end-11]
            stab, low = np.quantile(cut, [.5, .1], axis=0)
            ann = (nav[:, markets, :, 0].reshape(-1, 190) if end == T else
                   np.expm1(log[..., :end].sum(-1) * (365.2425 / DAYS[0, end])))
            med, p10 = np.quantile(ann, [.5, .1], axis=0)
            order = sorted(range(190), key=lambda i: (-stab[i], -low[i], -med[i], NAMES[i]))
            win = order[0]
            lock[f"{group}_{end}"] = NAMES[win]
            print(group, end, DATES[0, end], NAMES[win], "stabilità %, CAGR %",
                  round(stab[win]*100, 6), round(med[win]*100, 6),
                  "distacco pp", round(100*(stab[win]-stab[order[1]]), 6))
            for i, name in enumerate(NAMES):
                scores[group, str(end), name] = (stab[i], low[i], med[i], p10[i])
            if end == T and group == "TUTTI":
                assert np.sum(med == med.max()) == 1
                best = np.argmax(med)
                filt = next(i for i in order if i in pool)
                lock.update(cagr=NAMES[best], vincolo=NAMES[filt])
                print("CAGR scelto %", NAMES[best], 100*med[best],
                      "vincolo", NAMES[filt], 100*stab[filt])
    frozen = (OUT / "scelte.json").read_bytes()
    sig = hashlib.sha256(frozen).hexdigest()
    assert sig == (OUT / "sigillo.txt").read_text().strip()
    assert lock == json.loads(frozen), (lock, json.loads(frozen))
    print("Scelte coincidenti", len(lock), "sigillo", sig)
    compare("selezione.csv", scores, "origine mesi modello", "stabile p10fin med p10")
    compare("selezione.csv", {(k,): (r,) for k, r in zip(NAMES, risk)},
            "modello", "peggiorDeltaP90", lambda r: r["origine"] == "TUTTI" and r["mesi"] == "58")
    return lock


def subset(x, area):
    return x.reshape(-1, *x.shape[2:]) if area == "TUTTI" else x[:, REG.index(area)]


def verification(z, nav, lock):
    summary, annual, matched = {}, {}, {}
    for area in (*AREAS, "USA", "EU"):
        x = subset(nav, area)[:, :, 0]
        block = subset(z, area)
        log = block[:, :, 0, 9:]
        med = np.median(x, axis=0)
        dd = block[..., 1]
        loss = dd - dd[:, U:U+1]
        pass4 = (loss <= .01 + 1e-11).all(axis=2).sum(axis=0)
        for i, name in enumerate(NAMES):
            gap = x[:, i] - x[:, U]
            summary[area, name] = (len(x), med[i], np.quantile(x[:, i], .1),
                np.quantile(dd[:, i, 0], .9), med[i]-med[U], np.median(gap),
                (gap > EPS).sum(), (abs(gap) <= EPS).sum(), pass4[i])
        for begin, end in [(24, 36), (36, 48), (48, T)]:
            returns = np.expm1(log[..., begin:end].sum(-1))
            for origin in ("TUTTI", "ESTERI", "TR"):
                k = lock[f"{origin}_{begin-2}"]
                v = returns[:, NAMES.index(k)]
                ref = returns[:, U]
                annual[area, str(2022+begin//12), origin] = (k, end-begin, np.median(v),
                    np.median(ref), np.median(v)-np.median(ref), np.median(v-ref))
        if area not in AREAS:
            continue
        for i, j in zip(*np.triu_indices(24, 1)):
            gap = x[:, j] - x[:, i]
            matched[area, f"{CORE[j]} vs {CORE[i]}"] = (len(x), med[j]-med[i],
                np.median(gap), (gap > EPS).sum(), (abs(gap) <= EPS).sum(), (gap < -EPS).sum())
        print(area, "soglia individuale superata da", [NAMES[i] for i in np.flatnonzero(pass4 == len(x))])
        for n in (24, 190):
            a, b = np.argsort(-med[:n])[:2]
            print(area, n, NAMES[a], NAMES[b], "CAGR %", med[[a,b]]*100)
            # Omissione descrittiva senza risimulare lo stato. Durata residua effettiva.
            l = log[:, [a, b]]
            days = np.tile(np.diff(DAYS, axis=1), (len(VALID), 1)) if area == "TUTTI" else np.diff(DAYS[2:])
            years = (DAYS[0, -1] - days[:, None, :]) / 365.2425
            gaps = np.median(np.expm1((l.sum(-1, keepdims=True)-l)/years), axis=0)
            diff = (gaps[0]-gaps[1])*100
            print("Inversioni per omissione", (diff < -EPS).sum(), "min pp",
                  diff.min(), CAL[diff.argmin()], "luglio 2022", diff[6])
        for k in dict.fromkeys(["UNICA", "E14", lock["TUTTI_58"], lock["cagr"], lock["vincolo"],
                                lock["ESTERI_58"], lock["TR_58"], NAMES[np.argmax(med)]]):
            i = NAMES.index(k)
            print(k, "n, med, p10, DD90, Δmed, medΔ, vince, pari, rischio ok",
                  np.round(summary[area, k], 7), "peggior ΔDD pp", round(100*loss[:,i].max(), 5))
            bad = np.argwhere(loss[:, i] > .01 + 1e-11)
            if len(bad):
                j, sc = bad[0]
                print(" primo sforamento", (REG[j%3], VALID[j//3]) if area == "TUTTI"
                      else (area, VALID[j]), SC[sc], "pp", 100*loss[j,i,sc])
    cols = "n med p10 dd90 diffMed medDiff vince pari entro1"
    compare("risultati.csv.gz", summary, "area modello", cols, lambda r:r["fase"] == "verifica")
    compare("modelli.csv", {k:v for k,v in summary.items() if k[1] in set(CORE + list(lock.values()))},
            "area modello", cols, lambda r:r["fase"] == "verifica")
    compare("annuali.csv", annual, "area anno origine", "modello mesi medRend medUnica diffMed medDiff")
    compare("appaiati.csv", matched, "area contrasto", "n diffMed medDiff vince pari perde",
            lambda r: r["area"] in AREAS)


def bootstrap(z, nav):
    # Somme dirette su blocchi circolari, senza pesi di frequenza né boot*.npy.
    # L'ultimo dei dieci blocchi è troncato a quattro mesi.
    draw = np.random.default_rng(20261221+H).integers(T, size=(B, 10))
    log = subset(z, "TUTTI")[:, :, 0, 9:].T.copy()
    span = lambda n: sum(np.roll(log, -i, axis=0) for i in range(n))
    full, last = span(6), span(4)
    star = np.empty((B, 2, 190))
    for k in range(0, B, 20):
        sub = draw[k:k+20]
        total = last[sub[:, -1]]
        for j in range(9):
            total += full[sub[:, j]]
        if k == 0:
            idx = np.concatenate([np.arange(t, t+6) for t in sub[0]])[:T] % T
            np.testing.assert_allclose(total[0], log[idx].sum(0), atol=1e-12, rtol=0)
        sample = np.expm1(total / YEAR)
        star[k:k+len(sub), 0] = np.median(sample, axis=2)
        star[k:k+len(sub), 1] = np.median(sample[:, :, 2::3], axis=2)
    obs = np.array([np.median(subset(nav, a)[:, :, 0], axis=0) for a in AREAS])
    # Famiglia esplorativa, separata dai 24. Escursione degli errori centrati.
    wide = np.quantile(np.ptp(star-obs, axis=-1).max(axis=1), .95, method="higher")
    print("Banda 190, semilarghezza pp", wide*100)
    low, high = np.quantile(star, [.025, .975], axis=0)
    full_table = {(a, k): (obs[g, i], low[g, i], high[g, i], wide)
                  for g, a in enumerate(AREAS) for i, k in enumerate(NAMES)}
    # 276 differenze di mediane per campione, un solo massimo su 552 colonne.
    i, j = np.triu_indices(24, k=1)
    delta = obs[:, j] - obs[:, i]
    boot = star[:, :, j] - star[:, :, i]
    sd = np.std(boot, axis=0, ddof=1)
    active = sd > 1e-11
    errors = abs(boot-delta) / np.where(active, sd, np.inf)
    mx = errors.reshape(B, -1).max(axis=1)
    critical = np.sort(mx)[int(np.ceil((B-1)*.95))]
    lower, upper = [delta + sign*critical*np.where(active, sd, np.nan) for sign in (-1, 1)]
    tail = np.searchsorted(np.sort(mx), abs(delta)/np.where(active, sd, np.nan))
    p = np.where(active, (1+B-tail)/(B+1), np.nan)
    lo, hi = np.quantile(boot, [.025, .975], axis=0)
    print("Critico congiunto", critical, "sd minima", sd.min())
    pairs = {}
    for g, name in enumerate(AREAS):
        excludes = (lower[g] > 0) | (upper[g] < 0)
        print(name, "validi, significativi, p min", active[g].sum(), excludes.sum(), np.nanmin(p[g]))
        print("Intervalli semplici fuori zero", ((lo[g]>0) | (hi[g]<0)).sum())
        a, b = np.argsort(-obs[g,:24])[:2]
        for k, (left, right) in enumerate(zip(j, i)):
            label = f"{CORE[left]} vs {CORE[right]}"
            pairs[name, label] = (delta[g,k], lo[g,k], hi[g,k], lower[g,k], upper[g,k],
                                  p[g,k], str(active[g,k]), critical)
            if not active[g,k] or excludes[k] or p[g,k] == np.nanmin(p[g]):
                print(label, "Δ, inf, sup (pp)", 100*np.array([delta[g,k],lower[g,k],upper[g,k]]),
                      "pMax", p[g,k])
        for r in [b, U]:
            k = np.flatnonzero(((j==a)&(i==r))|((j==r)&(i==a))).item()
            sign = 1 if j[k] == a else -1
            ci = np.sort(sign*100*np.array([lower[g,k], upper[g,k]]))
            print(name, CORE[a], "-", CORE[r], "pp", sign*100*delta[g,k], ci, "pMax", p[g,k])
    keep = lambda r: r["area"] in AREAS and r["blocco"] == "6"
    compare("coppie.csv", pairs, "area contrasto",
            "delta lo hi simultLo simultHi pMax variabile critico", keep)
    compare("bootstrap.csv", full_table, "area modello", "med lo hi margine190", keep)


def timing(data):
    """Controllo sui regressori archiviati, senza riaprire la selezione.
    Rifit equivalente con intercetta non penalizzata e pesi area/mese/piano.
    """
    d = data.reshape(-1, data.shape[-2], 14)
    stamp, mature, region = d[0, :, 9:12].astype(int).T
    assert (d[:, :, 9:12] == d[0, :, 9:12]).all()
    complete = np.isfinite(d[..., :9]).all(-1)
    available = np.isfinite(d[..., :6]).all(-1)
    x = np.nan_to_num(d[..., :6])
    y = np.nan_to_num(d[..., 6:8])
    pred = np.full_like(y, np.nan)
    start = int(np.datetime64("2024-01", "M").astype(int))
    end = int(CAL[-1].astype(int))
    support = []
    for q in range(start, end+1, 3):
        fit = complete & (mature < q)
        assert not fit[:, stamp >= q].any()
        w = np.zeros_like(fit, float)
        for g in range(3):
            idx = np.flatnonzero(region == g)
            months = stamp[idx] - stamp.min()
            onehot = np.eye(T)[months]
            sizes = fit[:, idx] @ onehot
            count = (sizes > 0).sum(axis=1)
            support.append(count.min())
            assert count.min() >= 12
            w[:, idx] = fit[:, idx] / (3 * count[:, None] * np.maximum(1, sizes[:, months]))
            assert np.allclose(w[:, idx].sum(1), 1/3)
        w = w[..., None]
        center = (w*x).sum(1, keepdims=True)
        scale = np.sqrt((w*(x-center)**2).sum(1, keepdims=True))
        h = np.clip((x-center)/np.where(scale < 1e-10, 1., scale), -3, 3)
        h = np.concatenate((np.ones_like(w), h), axis=2)
        wt = (w*h).transpose(0, 2, 1)
        coef = np.linalg.solve(wt@h + np.diag([0]+[1]*6), wt@y)
        test = (stamp >= q) & (stamp < q+3)
        pred[:, test] = h[:, test] @ coef
    pred[~available] = np.nan
    pred[..., 0] = pred[..., 0].clip(0, 1)
    np.testing.assert_allclose(pred, d[..., 12:14], rtol=0, atol=1e-11, equal_nan=True)
    print("P/V trimestrali, min mesi maturi", min(support), "max scarto",
          np.nanmax(abs(pred-d[..., 12:14])), "previsioni doppie", np.isfinite(pred[..., 0]).sum())


def decisions():
    """Confronti sulle istruzioni di formazione, prima di protezioni ed esecuzione."""
    with np.load(HERE / "segnali_train.npz") as buf:
        train = buf["y"]
    with np.load(HERE / "segnali_valid.npz") as buf:
        valid = buf["y"][:-1]
    timing(np.concatenate([train, valid]))
    monthly, pv = [], {}
    for g, market in enumerate(REG):
        mask = np.load(CACHE / f"mask_{market}.npy").reshape(3, 100, -1)
        assert not (mask[:-1] & ~mask[1:]).any()
        assert all(len(np.unique(row, axis=0)) == 100 for row in mask)
        with np.load(CACHE / f"prices_{market}.npz") as f:
            days = f["dates"].astype("datetime64[D]")
            close = np.where(f["low_observed"], f["C"], np.nan)
        assert np.array_equal(days[days >= DATES[g, 0]][np.unique(
            days[days >= DATES[g, 0]].astype("datetime64[M]"), return_index=True)[1]], DATES[g])
        take = valid[0, 0, :, 11] == g
        local = valid[:, :, take, :]
        targets, raw = {}, {}
        for j, typ in enumerate(S["pred"]):
            s = local[:, j]
            with np.load(CACHE / f"plans_{market}_{typ}.npz") as f:
                idx = f["ix"]
                ix = idx[days[idx] >= DATES[g, 0]]
                p = f["plan"][VALID, -len(ix):]
            month = days[ix].astype("datetime64[M]").astype(int)
            ready = np.r_[days[ix[1:]+1].astype("datetime64[M]").astype(int), 999999]
            assert (s[..., 9] == month).all() and (s[..., 10] == ready).all()
            focus = s[:, month >= CAL[24].astype(int)].reshape(-1, 14)
            good = focus[np.isfinite(focus[:, [6, 7, 12, 13]]).all(1)]
            win, gain, prob, value = good[:, [6, 7, 12, 13]].T
            pv[typ, market] = (len(focus), np.isfinite(focus[:, 12]).sum(), len(good),
                np.mean((win-prob)**2), np.mean((win-.5)**2), np.mean((gain-value)**2), np.mean(gain**2))
            if typ == "D":
                print("P/V standard", market, np.array(pv[typ,market]))
            if typ == "NO_F7":
                continue
            raw[typ] = p[..., :2]
            # Ricostruzione delle proposte al rinnovo da nomi, volatilità e previsioni.
            names = p[..., :2].astype(int)
            ids = np.where((p[..., 3] < .5)[..., None], names[..., ::-1], names)
            assert (ids[..., 0] != ids[..., 1]).all() and ids.max() < close.shape[1]-2
            prices = close[(ix[:,None]-np.arange(64,0,-1))[None,:,:,None], ids[:,:,None,:]]
            ret = np.diff(np.log(prices), axis=2)
            ok = np.isfinite(ret).all(-1)
            vol = np.nanstd(np.where(ok[...,None], ret, np.nan), axis=2, ddof=1)
            top = np.maximum(p[..., 3], 1-p[..., 3])
            state = 2*(top > .7) + ((vol[...,0] > vol[...,1]) | (ok.sum(-1)<42))
            for name in CORE + ["V", S["aliases"]["base"]]:
                recipe = S["models"][name]
                if recipe["typ"] != typ:
                    continue
                if name == "F7":
                    w = np.maximum(p[..., 2], 1-p[..., 2])
                else:
                    tilt = np.array(list(map(int, recipe["rule"][1:])))[state]
                    w = top + np.where(top > .500001, (1-top)*tilt/4, 0)
                swap = (s[..., 13] > 0) & ((s[..., 12] > .5) if recipe["pol"] == "C"
                                        else (recipe["pol"] == "V"))
                w = np.where(swap, 1-w, w)
                weights = np.stack([w, 1-w], axis=-1)
                if recipe["reserve"]:
                    weights *= (1 - p[..., 4:5]/2)
                # Ordine canonico, senza identificativi a peso nullo.
                active = np.where(weights > 1e-12, ids, -1)
                order = active.argsort(axis=-1)
                targets[name] = np.concatenate([np.take_along_axis(t, order, axis=-1)
                                               for t in (active, weights)], axis=-1)
        pairs = [("S00", "S10"), ("S11", "A11"), ("S11", "S10"), ("V", S["aliases"]["base"]),
                 ("S00", "UNICA"), ("S11", "UNICA")]
        differences = np.array([(abs(targets[a]-targets[b]) > EPS).any(-1) for a,b in pairs])
        diff_ids = (raw["BOTH"] != raw["NO_CLUSTER"]).any(-1)
        print(market, "S00/S10, coppie diverse", diff_ids.sum(),
              "di cui con stessi pesi sui titoli attivi", (diff_ids & ~differences[0]).sum())
        monthly.append(np.array([differences[:,:,month==m].sum((1,2)) for m in CAL.astype(int)]))
        print(market, "piani", differences[0].size, "discordanti", differences.sum((1,2)),
              "conti coinvolti", differences.any(axis=2).sum(1))
    for region, arr in [("TUTTI", sum(monthly)), ("TR", monthly[2])]:
        for pair, row in zip(pairs, arr.T):
            print(region, pair, "discordanti", row.sum(), "mesi distinti", (row>0).sum())
    compare("previsioni.csv", pv, "selettore area", "possibili previsioni valide brier brier0 mseV mse0")


def daily(z):
    """Ricontrollo del drawdown base dai NAV giornalieri disponibili per i finalisti."""
    manifest = json.loads((OUT / "ricomposte.json").read_text())
    focus = [k for k in manifest if k in NAMES]
    assert {"UNICA", "S00", "S10", "S11", "F7", "V"} <= set(focus)
    assert all(S["models"][k] == manifest[k] for k in focus)
    ii = [list(manifest).index(k) for k in focus]
    jj = [NAMES.index(k) for k in focus]
    for g, region in enumerate(REG):
        with np.load(HERE / f"indice_{region}.npz") as f:
            dates = f["date"][int(f["start"]):].astype("datetime64[D]")
        idx = np.searchsorted(dates, DATES[g])
        assert np.array_equal(dates[idx], DATES[g])
        daily_nav = {}
        for start in np.unique(VALID//25*25):
            with np.load(HERE / f"ord_{region}_{start:03d}.npz") as f:
                paths = f["nav"].reshape(len(f["rs"]), len(manifest), len(dates))
                for r, path in zip(f["rs"], paths):
                    if r:
                        assert r not in daily_nav
                        daily_nav[r] = path[ii]
        assert sorted(daily_nav) == VALID.tolist()
        x = np.stack([daily_nav[r] for r in VALID])
        assert (x > 0).all()
        saved = z[:, g][:, jj, 0]
        np.testing.assert_allclose(x[..., [0,-1]], saved[..., 7:9], atol=1e-7, rtol=0)
        np.testing.assert_allclose(np.diff(np.log(x[..., idx]), axis=-1), saved[..., 9:],
                                   atol=1e-12, rtol=0)
        loss = 1 - x / np.maximum.accumulate(x, axis=-1)
        dd = loss.max(axis=-1)
        err = abs(dd - saved[..., 1]).max()
        assert err < 1e-12
        print(region, "MaxDD base", dd.size, "scarto", err)
        for key in ["UNICA", "S00", "S11", "F7"]:
            j = focus.index(key)
            print(region, VALID[0], key, "MaxDD %", 100*dd[0,j], "minimo relativo",
                  dates[loss[0,j].argmax()])


if __name__ == "__main__":
    print("NumPy", np.__version__)
    locked = selection()
    z, nav = load("valid", np.append(VALID, 0))
    verification(z, nav, locked)
    bootstrap(z, nav)
    decisions()
    daily(z)
    print("Controlli conclusi")
