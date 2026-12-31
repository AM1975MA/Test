"""ETF-RD-01. Riconcilia i prospetti F26 pubblicati. Nessun nuovo backtest."""
import csv
import math
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "research/perseo_20261124/et/f26/risultati"
AREE = ("TR", "USA", "EU")
SCENARI = ("c1", "c2", "s1", "s2")


def leggi(nome):
    with (BASE / (nome + ".csv")).open(encoding="utf-8-sig", newline="") as src:
        yield from csv.DictReader(src)


def fattore(riga):
    return 1 + float(riga["rendimento"]) / 100


def verifica(x, y, voce, tolleranza=0.0001):
    if not math.isclose(x, float(y), rel_tol=0, abs_tol=tolleranza):
        raise ValueError((voce, x, y))


def main():
    conti = {}
    for r in leggi("conti"):
        if r["gruppo"] == "FULL":
            k = r["area"], r["scenario"], r["conto"]
            if k in conti:
                raise ValueError(k)
            conti[k] = r
    mesi = defaultdict(list)
    for s in SCENARI:
        for r in leggi("mensili_" + s):
            if r["gruppo"] == "FULL":
                if r["scenario"] != s:
                    raise ValueError(s)
                mesi[r["area"], s, r["conto"]].append(r)
    verifica(len(conti), 134, 'conti F26')
    if set(mesi) != set(conti):
        raise ValueError(set(mesi) ^ set(conti))
    calendario = [f"{2020 + i // 12}-{1 + i % 12:02d}" for i in range(82)]
    errore = 0.0
    for k, serie in mesi.items():
        c = conti[k]
        if [m["mese"] for m in serie] != calendario:
            raise ValueError(k)
        saldo = 10000.0
        for r in serie:
            saldo *= fattore(r)
            errore = max(errore, abs(saldo - float(r["saldo"])))
            verifica(saldo, r["saldo"], k, 0.01)
        verifica(saldo, c["finale"], k, 0.01)
        verifica(sum(int(r["stallo"]) for r in serie), c["stallo82"], k)
        verifica(sum(float(r["costi"]) for r in serie), c["costi"], k, 0.01)
        for flag, campo, numero in [("forte", "forti", "n_forti"),
                                     ("ordinario", "ordinari", "n_ord")]:
            parte = [r for r in serie if r[flag] == "1"]
            verifica(len(parte), c[numero], k)
            verifica(100 * (math.prod(map(fattore, parte)) - 1), c[campo], k)
        altri = [r for r in serie if r["forte"] == "0"]
        verifica(100 * (math.prod(map(fattore, altri)) - 1), c["altri"], k)
    print(len(conti), "conti FULL,", 82 * len(conti), "saldi, errore massimo", errore)
    z = conti["TR", "c1", "Z"]
    print("Z, forti e altri (%)", z["forti"], z["altri"])
    for s in SCENARI:
        z, o, b = [conti["TR", s, n] for n in "ZOB"]
        print("TR", s, "B-O, B-Z, punti ordinari B-O",
              *(round(float(b[k]) - float(q[k]), 3)
                for k, q in [("finale", o), ("finale", z), ("ordinari", o)]))
    bande = list(leggi("bande"))
    verifica(len(bande), 720, "righe delle bande F26")
    print("Bande con limite > 0", sum(float(r["basso"]) > 0 for r in bande), "/", len(bande))
    for a in AREE:
        for s in SCENARI:
            for n in "ABCDE":
                for periodo in [82, 36]:
                    x, y = [mesi[a, s, q] for q in (n, "O")]
                    coppie = [(i, j) for i, j in zip(x, y)
                              if periodo == 82 or "2022" <= i["mese"][:4] <= "2024"]
                    verifica(len(coppie), periodo, (a, s, n))
                    d = 10000 * sum(math.log(fattore(i) / fattore(j))
                                    for i, j in coppie) / periodo
                    righe = [r for r in bande if (r["area"], r["scenario"], r["conto"],
                             r["gruppo"], r["periodo"]) == (a, s, n, "FULL", str(periodo))]
                    if sorted(int(r["blocco"]) for r in righe) != [3, 6, 12]:
                        raise ValueError((a, s, n, periodo))
                    for r in righe:
                        verifica(d, r["media_log_pb"], (a, s, n, periodo))
    scenari_verificati = []
    for r in leggi("omissioni"):
        if (r["area"], r["conto"], r["base"], r["periodo"]) != ("TR", "B", "O", "ord"):
            continue
        s = r["scenario"]
        scenari_verificati.append(s)
        esclusi = set(r["tolti"].split())
        verifica(len(esclusi), 3, s)
        for esclusioni, campo in [(set(), "delta"), (esclusi, "senza3")]:
            b, o = [math.prod(fattore(i) for i in mesi["TR", s, n]
                              if i["ordinario"] == "1" and i["mese"] not in esclusioni)
                    for n in "BO"]
            verifica(100 * (b - o), r[campo], s)
        print(s, "ordinari B-O, con e senza i tre mesi già indicati", r["delta"], r["senza3"])
    if sorted(scenari_verificati) != sorted(SCENARI):
        raise ValueError(scenari_verificati)
    print("Riconciliazione completata. Nessuna verifica esterna di prezzi o disponibilità.")


if __name__ == "__main__":
    main()
