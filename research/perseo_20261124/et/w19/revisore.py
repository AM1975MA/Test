"""Revisione indipendente dei contributi e delle esclusioni W19, in sola lettura.

Dalla radice di replica eseguire python -B W19/revisore.py.
Usa le posizioni ricostruite giorno per giorno dai movimenti W17, senza
richiamare il motore del conto o il costruttore delle esclusioni.
"""
import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd


def prezzi(area):
    with np.load(f"rebuild/senza/grid_{area}d2.npz") as q:
        giorni = pd.DatetimeIndex(q["dates"])
        nomi = q["tickers"][:-2]
        if area != "TR":
            return giorni, nomi, q["O"][:, :-2], None
    with np.load("conto_TR/assi.npz") as a:
        np.testing.assert_array_equal(a["names"], nomi)
        np.testing.assert_array_equal(a["dates"], giorni.values)
    with np.load("conto_TR/barre.npz") as a:
        barre = a["raw"]
        op = barre[:, :, 0]
        validi = np.isfinite(op) & (op > 0) & (a["pc"] > 0)
        mark = pd.DataFrame(op).where(validi).ffill().fillna(1).to_numpy()
        return giorni, nomi, mark, np.nan_to_num(barre[:, :, 5])


def contributi(operazioni, prezzi, dividendi, inizio, fine):
    # La prima apertura di fine periodo valorizza le posizioni già detenute.
    # Nessun eseguito all'apertura di fine entra nei rendimenti precedenti.
    assert operazioni["day"].min() >= inizio
    o = operazioni[operazioni["day"] < fine]
    pnl = {}
    for j in np.unique(o["id"]):
        x = o[o["id"] == j]
        mov = np.bincount(x["day"] - inizio, weights=x["qty"], minlength=fine-inizio)
        pos = np.cumsum(mov)
        assert (pos >= 0).all()
        variazione = np.diff(prezzi[inizio:fine+1, j])
        if dividendi is not None:
            variazione += dividendi[inizio+1:fine+1, j]
        scarto = x["qty"] @ (prezzi[x["day"], j] - x["price"])
        pnl[j] = pos @ variazione + scarto - x["fee"].sum()
    return pnl


def verifica(cartella):
    assert __debug__
    w17 = Path("W17/privato")
    meta = pd.read_csv(w17/"universo.csv", keep_default_na=False)
    settori = pd.read_csv(cartella/"settori.csv", keep_default_na=False)
    pd.testing.assert_frame_equal(settori.drop(columns="settore"),
                                  meta[["market", "ticker", "indice", "gruppo17"]])
    # Controlli mirati sugli errori di corrispondenza testuale della prima tassonomia.
    altri = settori[settori.market != "USA"]
    generici = altri.indice.str.contains("goldman sachs|intermediate|ex financials|ex reits|"
                                          "dow jones industrial average|infrastructure capital preferred")
    assert altri.loc[generici, "settore"].eq("").all()
    assert altri.loc[altri.indice.str.contains("biotech"), "settore"].eq("salute").all()
    rango = pd.read_csv(cartella/"rango.csv", dtype={"chiave": str}, keep_default_na=False)
    rango = rango.set_index(["gruppo", "area", "tipo", "rango"], verify_integrity=True)
    uni = pd.read_csv(cartella/"universi.csv", keep_default_na=False)
    uni = uni.set_index(["gruppo", "area", "scenario"], verify_integrity=True)
    gruppi = ["FULL"] + [f"{i:02}{a}" for i in range(1, 16) for a in "AB"]
    etichette = {"E": "ticker", "F": "gruppo17", "S": "settore", "X": "ticker"}
    casi = ("1", "2", "3", "12", "13", "23", "123")
    errori, saldi, ripieghi = [], [], []
    conteggio = 0
    with np.load(cartella/"universi.npz") as u:
        for area in ("TR", "USA", "EU"):
            giorni, nomi, op, div = prezzi(area)
            t = meta.loc[meta.market == area].copy().reset_index(drop=True)
            t["settore"] = settori.loc[settori.market == area, "settore"].values
            np.testing.assert_array_equal(t.ticker, nomi)
            for g in gruppi:
                ammessi = np.ones(len(t), bool) if g == "FULL" else t[g].to_numpy(bool)
                np.testing.assert_array_equal(ammessi, u[f"{g}_{area}_B"])
                with np.load(w17/g/f"{area}_conti.npz") as f:
                    for post in (False, True):
                        da, a = ("2024-01-01", "2026-11-01") if post else ("2022-04-01", "2023-12-01")
                        start, stop = giorni.searchsorted([pd.Timestamp(da), pd.Timestamp(a)])
                        data = str(giorni[stop].date())
                        ordini = f["G_ord" if post else "ordini_R10_UNICA"]
                        pnl = contributi(ordini, op, div, start, stop)
                        assert ammessi[list(pnl)].all()
                        atteso = f["G" if post else "interno_R10_UNICA"][stop-start]
                        saldi.append(abs(sum(pnl.values()) + 10000 - atteso))
                        for k in ("X" if post else "EFS"):
                            nom = t[etichette[k]].astype(str).to_numpy()
                            somme = defaultdict(float)
                            for j, valore in pnl.items():
                                if nom[j]:
                                    somme[nom[j]] += valore
                            top = sorted(somme, key=lambda x: (-somme[x], x))[:3]
                            if len(top) < 3:
                                assert k == "S"
                                storici = (t.prima != "") & (t.prima < "2023-12-01")
                                possibili = sorted(set(nom[ammessi & storici]) - set(top) - {""})
                                ripieghi.append((g, area, possibili[:3-len(top)]))
                                top += possibili[:3-len(top)]
                            assert len(top) == 3
                            for i, nome in enumerate(top, 1):
                                r = rango.loc[(g, area, k, i)]
                                assert r.chiave == nome and r.taglio == data
                                assert r.in_portafoglio == (nome in somme) and r.negoziati == len(pnl)
                                errori.append(abs(r.contributo - somme.get(nome, 0.)))
                            for c in casi if k in "EX" else ("1", "12", "123"):
                                scen = k + c
                                ri = uni.loc[(g, area, scen)]
                                remove = {top[int(j)-1] for j in c}
                                esclusi = ammessi & np.isin(nom, list(remove))
                                resta = ammessi & ~esclusi
                                assert ri.livello == len(c) and ri.taglio == data and ri.retro == int(post)
                                assert (ri.prima, ri.rimossi, ri.dopo) == (ammessi.sum(), esclusi.sum(), resta.sum())
                                assert set(ri.nomi.split(",")) == set(nomi[esclusi])
                                np.testing.assert_array_equal(u[f"{g}_{area}_{scen}"], resta)
                                conteggio += 1
        assert len(u.files) == conteggio + 93 == 1953
    assert len(saldi) == 186 and max(saldi) < 1e-6
    assert conteggio == len(uni) == 1860
    assert len(errori) == len(rango) == 1116 and max(errori) < 1e-6
    print(f"Maschere di esclusione verificate {conteggio}, contributi verificati {len(errori)}")
    print(f"Scarto assoluto massimo sui contributi {max(errori):.4g}, sui saldi {max(saldi):.4g}")
    print("Integrazioni per temi non negoziati", ripieghi)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Attivare le asserzioni di Python")
    p = argparse.ArgumentParser()
    p.add_argument("--cartella", type=Path, default=Path("W19/privato"))
    verifica(p.parse_args().cartella)
