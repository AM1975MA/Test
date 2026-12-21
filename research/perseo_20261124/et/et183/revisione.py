#!/usr/bin/env python3
"""ET183. Verifica del misto sui soli 210 abbinamenti di selezione.

Dalla radice del progetto, per il riscontro a pesi uguali e il raccordo ET182
    python3 tmp183/revisione.py --regola EXTRA --pesi terzi

I rendimenti e le perdite nell'output JSON sono frazioni. I pesi sono percentuali.
Nessuna ottimizzazione, importazione di codice di progetto o scrittura di file.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from numpy.lib import format as npy

RADICE = Path(__file__).resolve().parents[1]
OUT = RADICE / "et182" / "out"
AREE = ("USA", "EU", "TR")
REGOLE = ("EXTRA", "MAIN", "POST", "UNICA")
SELEZIONE = tuple(base + r for base in (0, 100, 200) for r in range(1, 71))
FX_SHA256 = "7f0d9e7a660a3feec345ee0d3cca02cc1f6863d24e0a50cfa5091e4c987ce4fc"
COSTO = 30 / 10_000


def leggi_pesi(testo):
    vettori = testo.split(";")
    if len(vettori) not in (1, 3):
        raise argparse.ArgumentTypeError("Servono uno o tre vettori di pesi")
    pesi = []
    for v in vettori:
        if v.strip().lower() == "terzi":
            pesi.append(np.full(3, 1 / 3))
            continue
        try:
            p = np.array(v.split(","), dtype=float)
        except ValueError as exc:
            raise argparse.ArgumentTypeError("Attesi tre numeri o 'terzi'") from exc
        if (p.size != 3 or not np.isfinite(p).all() or (p < 0).any()
                or (p > 100).any() or abs(p.sum() - 100) > 1e-8):
            raise argparse.ArgumentTypeError("USA,EU,TR devono essere non negativi e sommare a 100")
        pesi.append(p / p.sum())
    return np.array(pesi)


def conto(area, regola):
    """Accesso per offset nel membro NPY. Decodifica solo le serie richieste."""
    post = regola == "POST"
    file = OUT / f"nav_{area}{'_POST' if post else ''}.npz"
    with ZipFile(file) as z:
        giorni = npy.read_array(io.BytesIO(z.read("days.npy")), allow_pickle=False)
        giorni = giorni.astype("datetime64[D]")
        if np.isnat(giorni).any() or np.any(giorni[1:] <= giorni[:-1]):
            raise ValueError(f"Calendario non valido in {file}")
        if post:
            nomi = ["POST"]
            attesa = (300, giorni.size)
        else:
            nomi = npy.read_array(io.BytesIO(z.read("strategies.npy")), allow_pickle=False).tolist()
            attesa = (300, len(nomi), giorni.size)
        col = nomi.index(regola)
        serie = np.empty((giorni.size, len(SELEZIONE)))
        with z.open("nav.npy") as f:
            if npy.read_magic(f) != (1, 0):
                raise ValueError(f"Versione NPY inattesa in {file}")
            forma, fortran, tipo = npy.read_array_header_1_0(f)
            if forma != attesa or fortran or tipo != np.dtype("<f8"):
                raise ValueError(f"Disposizione NAV inattesa in {file}")
            base, passo = f.tell(), giorni.size * tipo.itemsize
            for j, r in enumerate(SELEZIONE):
                offset = base + ((r - 1) * len(nomi) + col) * passo
                f.seek(offset)
                serie[:, j] = np.frombuffer(f.read(passo), dtype=tipo, count=giorni.size)
    if not np.isfinite(serie).all() or np.any(serie <= 0):
        raise ValueError(f"NAV non valido in {file} sulla selezione")
    return giorni, serie


def cambio(giorni):
    dati = (RADICE / "et183" / "eurusd.csv").read_bytes()
    if hashlib.sha256(dati).hexdigest() != FX_SHA256:
        raise ValueError("Impronta del cambio diversa dal piano ET183")
    righe = list(csv.DictReader(io.StringIO(dati.decode("utf-8"))))
    date = np.array([r["date"] for r in righe], dtype="datetime64[D]")
    tassi = np.array([r["usd_per_eur"] for r in righe], dtype=float)
    if (np.isnat(date).any() or np.any(date[1:] <= date[:-1])
            or not np.isfinite(tassi).all() or np.any(tassi <= 0)):
        raise ValueError("Serie EURUSD non valida")
    ix = np.searchsorted(date, giorni, side="left") - 1
    if np.any(ix < 0) or not np.all(date[ix] < giorni):
        raise ValueError("Manca un fixing strettamente precedente")
    return tassi[ix]


def ingressi(regola, annuali):
    conti = [conto(m, regola) for m in AREE]
    giorni = conti[0][0]
    for date, _ in conti[1:]:
        giorni = np.intersect1d(giorni, date)
    if (len(giorni) != 1196 or str(giorni[0]) != "2022-01-03"
            or str(giorni[-1]) != "2026-11-02"):
        raise ValueError("Date comuni diverse dal piano ET183")
    if annuali:
        giorni = giorni[giorni >= np.datetime64("2024-01-01")]
    _, piani = np.unique(giorni.astype("datetime64[M]"), return_index=True)
    if len(piani) != (35 if annuali else 59) or piani[-1] != len(giorni) - 1:
        raise ValueError("Calendario mensile inatteso")
    locali = np.stack([nav[date.searchsorted(giorni)] for date, nav in conti], axis=2)
    return giorni, piani, locali


def percorso(prezzi, obiettivi, aliquota):
    """Quote costanti tra due piani. Il piano finale non è tra gli obiettivi."""
    nav = np.ones((len(prezzi), 2, prezzi.shape[1]))
    quote = obiettivi[0] / prezzi[0]
    for t in range(1, len(prezzi)):
        posizioni = quote * prezzi[t]
        lordo = posizioni.sum(axis=1)
        nav[t, 0] = nav[t, 1] = lordo
        if t in obiettivi:
            w = obiettivi[t]
            mosso = np.abs(lordo[:, None] * w - posizioni).sum(axis=1)
            nav[t, 1] -= aliquota * mosso
            quote = nav[t, 1, :, None] * w / prezzi[t]
    return nav


def perdita(serie):
    picco = np.maximum.accumulate(serie, axis=0)
    return 1 - np.min(serie / picco, axis=0)


def misure(giorni, nav):
    # Da pre a pre. Il post dell'ultimo giorno di un anno spetta all'anno entrante.
    serie = nav.reshape(-1, nav.shape[-1])[:-1]
    fattore = serie[-1] / serie[0]
    anni = (giorni[-1] - giorni[0]) / np.timedelta64(1, "D") / 365.2425
    return fattore - 1, fattore ** (1 / anni) - 1, perdita(serie)


def sintesi(giorni, risultati):
    rendimento, cagr, dd = risultati
    p10, med, p90 = np.quantile(cagr, [.1, .5, .9], method="linear")
    dd50, dd90 = np.quantile(dd, [.5, .9], method="linear")
    return dict(inizio=str(giorni[0]), fine=str(giorni[-1]), aperture=len(giorni),
                rendimento_mediano=np.median(rendimento),
                cagr_p10=p10, cagr_mediano=med, cagr_p90=p90, dd_mediano=dd50, dd_p90=dd90,
                n_dd_oltre_25=int(np.sum(dd > .25)), quota_dd_oltre_25=np.mean(dd > .25),
                quota_cagr_oltre_30_dd_entro_25=np.mean((cagr > .30) & (dd <= .25)))


def riferimento_et182():
    """Blocchi ET182 di 300 righe ordinati per r. Saltare prima di decodificare."""
    valori = []
    with gzip.open(OUT / "comuni_conti.csv.gz", "rb") as f:
        if f.readline().strip().split(b",")[:6] != b"name mix r cagr dd dd_m".split():
            raise ValueError("Intestazione ET182 inattesa")
        for i, riga in enumerate(f):
            if i % 100 >= 70 or not riga.startswith(b"EXTRA,MIX,"):
                continue
            campi = riga.split(b",", 6)
            if int(campi[2]) != SELEZIONE[len(valori)]:
                raise ValueError("Ordine degli abbinamenti ET182 inatteso")
            valori.append([float(x) for x in campi[3:6]])
            if len(valori) == len(SELEZIONE):
                break
    if len(valori) != len(SELEZIONE):
        raise ValueError("Riferimenti ET182 incompleti")
    return np.array(valori).T


def raccordo(giorni, piani, locali, obiettivi):
    nav = percorso(locali, obiettivi, 0.)
    risultati = misure(giorni, nav)
    dd_m = perdita(nav[piani, 0])
    calcolo = np.stack((risultati[1], risultati[2], dd_m))
    errori = np.max(np.abs(calcolo - riferimento_et182()), axis=1)
    if not np.all(errori <= 1e-10):
        raise ValueError(f"Scarti ET182 oltre 1e-10 su CAGR, DD o DD mensile {errori}")
    return dict(**sintesi(giorni, risultati), dd_mensile_p90=np.quantile(dd_m, .90),
                max_scarto_assoluto=dict(zip(("cagr", "dd", "dd_m"), errori.tolist())))


def verifica(regola, pesi, dettaglio=False):
    annuali = len(pesi) == 3
    giorni, piani, locali = ingressi(regola, annuali)
    obiettivi = {t: pesi[int(str(giorni[t])[:4]) - 2024 if annuali else 0]
                 for t in piani[:-1]}
    euro = locali.copy()
    euro[:, :, 0] /= cambio(giorni)[:, None]
    nav = percorso(euro, obiettivi, COSTO)
    risultati = misure(giorni, nav)
    esito = dict(regola=regola, n=len(SELEZIONE), pesi_pct_usa_eu_tr=(100 * pesi).tolist(),
                 mesi=len(piani) - 1, piani_soggetti_a_costo=len(piani) - 2,
                 primo_ribilanciamento=str(giorni[piani[1]]),
                 ultimo_ribilanciamento=str(giorni[piani[-2]]),
                 eur_30pb=sintesi(giorni, risultati))
    if annuali:
        _, inizi = np.unique(giorni.astype("datetime64[Y]"), return_index=True)
        esito["anni"] = {}
        for a, b in zip(inizi, [*inizi[1:], len(giorni) - 1]):
            tratto = slice(a, b + 1)
            esito["anni"][str(giorni[a])[:4]] = sintesi(
                giorni[tratto], misure(giorni[tratto], nav[tratto]))
    elif regola == "EXTRA" and np.all(pesi[0] == pesi[0, 0]):
        esito["et182_cambio_fermo_0pb"] = raccordo(giorni, piani, locali, obiettivi)
    if dettaglio:
        esito["abbinamenti"] = [
            dict(r=r, taglia=40 + 20 * ((r - 1) // 100), replica=1 + (r - 1) % 100,
                 rendimento=ret, cagr=cagr, dd=dd)
            for r, ret, cagr, dd in zip(SELEZIONE, *risultati)]
    return esito


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--regola", choices=REGOLE, required=True)
    parser.add_argument("--pesi", type=leggi_pesi, required=True,
                        help="'40,30,30' o 'terzi' dal 2022, tre vettori separati da ';' dal 2024")
    parser.add_argument("--dettaglio", action="store_true", help="Includi i 210 risultati individuali")
    args = parser.parse_args()
    print(json.dumps(verifica(args.regola, args.pesi, args.dettaglio), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
