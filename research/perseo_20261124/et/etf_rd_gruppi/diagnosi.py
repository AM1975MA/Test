"""ETF-RD-G. Rilettura delle terne c1, senza rendimenti posteriori o ordini."""
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path(__file__).parent
BASE = Path("tmp8/data")
assert __debug__


def rho(x, y, index=None):
    """Correlazioni con x, una per colonna di y."""
    v = np.column_stack((x, y))
    v -= v.mean(0)
    if index is not None:
        z = index - index.mean()
        assert z @ z > 1e-14
        v -= np.outer(z, (z @ v) / (z @ z))
    norm = np.linalg.norm(v, axis=0)
    d = norm[0] * norm[1:]
    return np.divide(v[:, 0] @ v[:, 1:], d, out=np.full(len(d), np.nan), where=d > 1e-14)


def pair(h, a, u, v, candidates, e, family, ctrl=None):
    # h è la data del piano. Le aperture più recenti sono quelle di h−1.
    bm = int(e["bm"])
    assert h >= 66
    op = e["op"][h-66:h]
    ans = dict(famiglia=int(family[u] == family[v]))
    if ctrl is None:
        valid = e["ok"][h-66:h] & (op > 0) & np.isfinite(op)
        good = valid.all(axis=0)
        if not good[[a, bm, u, v]].all():
            return ans
        r = np.diff(np.log(np.where(valid, op, 1.0)), axis=0)
        x = r[:60]
        z = x[:, bm]
        q = candidates[good[candidates] & (family[candidates] != family[u])]
        assert len(q) >= 2
        raw = rho(x[:, u], x[:, v])[0]
        net = rho(x[:, u], x[:, v], z)[0]
        typical = np.nanmedian(rho(x[:, u], x[:, q]))
        typ_net = np.nanmedian(rho(x[:, u], x[:, q], z))
        ans.update(rho=raw, residua=net, rosa=typical, rosa_res=typ_net,
                   oltre_rosa=float(raw > typical), oltre_res=float(net > typ_net))
        keep = good & (e["med"][h] > 0) & ~np.isin(family, family[[a, bm]])
        i = np.flatnonzero(keep)
        ix = i[np.unique(family[i], return_index=True)[1]]
        assert len(ix) >= 7

        def peers(j, banned):
            use = ix[~np.isin(family[ix], family[banned])]
            X = x[:, use] - x[:, use].mean(0)
            Y = x[:, j] - x[:, j].mean()
            cor = Y @ X / (np.linalg.norm(Y) * np.linalg.norm(X, axis=0) + 1e-15)
            order = np.argsort(-cor, kind="stable")[:5]
            return use[order], cor[order]
        tr = op[-25:] * e["vol"][h-25:h]
        recent = r[-5:].sum(0)
    else:
        # Controllo aggiunto dopo la prima lettura. I primi 7 bastano per 2 esclusioni.
        cache, x, recent, tr = ctrl
        z = x[:, bm]
        def peers(j, banned):
            arr = cache[j]
            top = arr[~np.isin(family[arr], family[banned])][:5]
            return top, None

    p, cp = peers(u, [u])
    q, cq = peers(v, [v])
    ans["comuni"] = len(np.intersect1d(family[p], family[q]))
    if ctrl is None:
        ans["positivo"] = int(min(cp.min(), cq.min()) > 0)
    ans["nessun_vicino"] = int(ans["comuni"] == 0)
    p, _ = peers(u, [u, v])
    q, _ = peers(v, [u, v])
    left, right = np.setdiff1d(p, q), np.setdiff1d(q, p)
    assert len(left) == len(right)
    if len(left) < 3:
        return ans
    assert len(np.unique(family[np.r_[left, right]])) == 2*len(left)
    A, B = x[:, left].mean(1), x[:, right].mean(1)
    c = rho(A, B)[0]
    d = rho(A, B, z)[0]
    e1 = rho(A[:30], B[:30], z[:30])[0]
    e2 = rho(A[30:], B[30:], z[30:])[0]
    if not np.isfinite([c, d, e1, e2]).all():
        return ans
    ans["neg_indice"] = int(d < 0)
    ans["neg_tutte"] = int(max(d, e1, e2) < 0)
    ans.update(gruppi=c, gruppi_res=d, entrambe_neg=int(max(e1, e2) < 0),
               segno_cambia=int(e1*e2 < 0), da_pos_a_neg=int(c > 0 and d < 0))
    l, rr = recent[left] - recent[bm], recent[right] - recent[bm]
    ans["opposti_ass"] = int(recent[left].mean()*recent[right].mean() < 0)
    ans["opposti_rel"] = int(l.mean()*rr.mean() < 0)
    ans["ampiezza"] = int(ans["opposti_rel"] and (l*l.mean() > 0).mean() > 0.5
                           and (rr*rr.mean() > 0).mean() > 0.5)
    ans["primo_forte"] = int(l.mean() > 0 > rr.mean())
    def activity(j):
        data = tr[:, j]
        if not (np.isfinite(data).all() and (data >= 0).all() and
                (data[:-5].mean(0) > 0).all()):
            return np.nan
        return np.median(data[-5:].mean(0)/data[:-5].mean(0)) - 1
    sa, sb = activity(left), activity(right)
    if np.isfinite(sa) and np.isfinite(sb):
        ans["attivita_opposta"] = int(sa*sb < 0)
        ans["entrambe_attive"] = int(min(sa, sb) > 0)
        ans["ampie_attive"] = ans["ampiezza"] * ans["entrambe_attive"]
        ans["forte_attivo_debole_calante"] = int(ans["ampiezza"] and
            l.mean()*sa > 0 and rr.mean()*sb > 0)
    return ans


def controllo(h, a, u, v, C, e, family, main):
    if "comuni" not in main:
        return []
    bm = int(e["bm"])
    op = e["op"][h-66:h]
    valid = e["ok"][h-66:h] & (op > 0) & np.isfinite(op)
    good = valid.all(axis=0)
    i = np.flatnonzero(good & (e["med"][h] > 0) & ~np.isin(family, family[[a, bm]]))
    ix = i[np.unique(family[i], return_index=True)[1]]
    cand = C[good[C] & ~np.isin(family[C], family[[u,v,a,bm]])]
    cand = cand[np.unique(family[cand], return_index=True)[1]]
    js = np.r_[u, v, cand]
    r = np.diff(np.log(np.where(valid, op, 1.0)), axis=0)
    x = r[:60]
    cen = x - x.mean(0)
    norm = np.linalg.norm(cen, axis=0)
    cor = cen[:, js].T @ cen[:, ix] / (norm[js, None]*norm[ix] + 1e-15)
    top = ix[np.argsort(-cor, kind="stable", axis=1)[:, :7]]
    cache = (dict(zip(js, top)), x, r[-5:].sum(0), op[-25:] * e["vol"][h-25:h])
    check = pair(h, a, u, v, C, e, family, cache)
    for k in check:
        np.testing.assert_allclose(check[k], main[k], rtol=0, atol=1e-12)
    return [pair(h, a, u, j, C, e, family, cache) for j in cand]


def run(m, controls):
    base = Path("sim26") / m
    t = pd.read_csv(base / "FULL_scelte.csv")
    chosen = t[(t.osservatore == "c1") & (t.scelto != t.proposto)]
    with np.load(base / "FULL_liste.npz") as f:
        if m == "EU":
            assert "ranghi" not in f and len(chosen) == 0
            return [], dict(mercato=m, terne=0, date=0, stabili=0, variabili=0, date_var=0)
        scores = pd.DataFrame(f["ranghi"])
    with np.load("sim8/" + m + "_mercato.npz") as f:
        e = {k:f[k] for k in ("op", "ok", "bm", "med", "vol", "days")}
    tab = pd.read_csv(BASE/"W17/privato/universo.csv")
    with np.load(BASE/f"Perseo_F29/frozen/corrette/{m}.npz") as f:
        group = tab[tab.market == m].set_index("ticker").loc[f["names"]].gruppo17
    assert group.notna().all() and len(group) == e["op"].shape[1]
    family = pd.factorize(group)[0]
    lookup = chosen.set_index(["h", "proposto"], verify_integrity=True)
    by = scores.groupby([0,1])
    assert len(by) == len(chosen) == dict(TR=53, USA=40)[m]
    rows = []
    for (hh, b), block in by:
        h = int(hh)
        rec = lookup.loc[(h, int(b))]
        X = block.to_numpy()
        C, sc = X[:, 2].astype(int), X[:, 3:6]
        assert len(np.unique(C)) == len(C)
        w = C[np.argmax(sc, axis=0)]
        assert (len(set(w)) == 1) == rec.accordo
        if w[0] == w[1] == w[2]:
            continue
        di = np.flatnonzero(w != w[0])
        for method, j in [("lontana", di[-1]), ("vicina", di[0])]:
            ans = pair(h, int(rec.uscita), w[0], w[j], C, e, family)
            if method == "lontana":
                comp = controllo(h, int(rec.uscita), w[0], w[j], C, e, family, ans)
                for key in ["nessun_vicino","neg_indice","neg_tutte","opposti_rel","ampiezza",
                            "ampie_attive","forte_attivo_debole_calante"]:
                    values = [z[key] for z in comp if key in z]
                    if key in ans and values:
                        controls.append((m,h,key,ans[key],np.mean(values),len(values)))
            rows.append(dict(mercato=m, variante=method, h=h, ritardo=j,
                             pari=int(any((sc == sc.max(0)).sum(0)>1)), **ans))
    assert len(rows) == dict(TR=82, USA=66)[m]
    dates = chosen.loc[chosen.accordo == 0, "data"]
    info = dict(mercato=m, terne=len(by), date=chosen.h.nunique(),
                stabili=int(chosen.accordo.sum()), variabili=len(dates),
                date_var=dates.nunique(), inizio=dates.min(), fine=dates.max())
    return rows, info


def summarize(d):
    stats = []
    for (m, method), t in d.groupby(["mercato","variante"]):
        def add(key, s, indicator=False):
            v = s.dropna()
            avg_dates = v.groupby(t.loc[v.index, "h"]).mean()
            stats.append(dict(mercato=m, confronto=method, metrica=key,
                n=len(v), date=len(avg_dates), totale=int(v.sum()) if indicator else None,
                media=v.mean(), mediana=v.median(), media_per_data=avg_dates.mean()))
        scalar = ("rho","residua","rosa","rosa_res","comuni","gruppi","gruppi_res")
        for key in t.columns[4:]:
            add(key, t[key], key not in scalar)
        for key in ("rho","residua","gruppi","gruppi_res"):
            v = t[key].dropna()
            add(key+"_neg", v < 0, True)
            add(key+"_alta", v >= .8, True)
        v = t.comuni.dropna()
        add("zero_comuni", v == 0, True)
        add("almeno_tre_comuni", v >= 3, True)
    return pd.DataFrame(stats)


if __name__ == "__main__":
    allrows, info, controls = [], [], []
    for m in ["TR","USA","EU"]:
        rows, summary = run(m,controls)
        allrows.extend(rows)
        info.append(summary)
    pd.DataFrame(info).to_csv(OUT/"copertura.csv", index=False)
    summarize(pd.DataFrame(allrows)).to_csv(OUT/"aggregati.csv", index=False, float_format="%.8g")
    ctrl = pd.DataFrame(controls, columns=["mercato","h","metrica","osservata","controllo","alt"])
    out = []
    for (m,key), b in ctrl.groupby(["mercato","metrica"]):
        day = b.groupby("h")[["osservata","controllo"]].mean()
        out.append(dict(mercato=m, metrica=key, n=len(b), date=len(day),
            alternative_mediane=b.alt.median(), osservata=b.osservata.mean(), controllo=b.controllo.mean(),
            osservata_date=day.osservata.mean(), controllo_date=day.controllo.mean()))
    pd.DataFrame(out).to_csv(OUT/"confronto.csv", index=False, float_format="%.8g")
