"""Chronological selection, paired validation, exact baseline and prefix checks."""
from pathlib import Path
import argparse
import json
import sys
import zipfile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"u98"))
from valuta import paired, audit_prefix
from segnali import PAIRS, PERIODS

MARKETS = ["EU", "USA", "TR"]


def read(root, market, name="origini.csv.gz"):
    return pd.read_csv(root/market/name)


def select(stage, root, out):
    lock_path = out/"scelte.json"
    lock = {} if stage == "vol" else json.loads(lock_path.read_text())
    rows = []
    families = ["vol"] if stage == "vol" else PAIRS
    for family in families:
        candidates = [5, 21] if stage == "vol" else PERIODS
        ranking = []
        for p in candidates:
            model, control = (f"vol{p}", "storico") if stage == "vol" else (f"{family}.{p}_fase", f"{family}.{p}_cos")
            gain = []
            for market in MARKETS:
                d = read(root, market)
                assert d.fine.max() <= "2023-12-31"
                scores = d.groupby("metodo").mean(numeric_only=True)
                def delta(k):
                    return 1 - scores.loc[model, k]/scores.loc[control, k]
                gain.append(delta("errore"))
                rows.append((family, p, market, model, control, d.origine.nunique(), gain[-1], delta("errore_vol")))
            ranking.append(np.mean(gain))
        winner = int(candidates[np.argmax(ranking)])
        if stage == "vol":
            lock["lag_vol"] = winner
        else:
            lock.setdefault("periodi", {})[family] = winner
    lock_path.write_text(json.dumps(lock, indent=2)+"\n")
    pd.DataFrame(rows, columns="coppia sedute mercato modello controllo origini riduzione_percorso riduzione_vol".split()).to_csv(out/f"sviluppo_{stage}.csv", index=False)


def evaluate(full, short, out):
    lock = json.loads((out/"scelte.json").read_text())
    vol = f"vol{lock['lag_vol']}"
    stats, contrasts, annual, turns, checks = [], [], [], [], []
    dispersion = []
    for m in MARKETS:
        d = read(full, m)
        stats.append(d.groupby("metodo", as_index=False).agg(
            date=("origine", "count"), esempi=("famiglie", "sum"), attive=("attive", "sum"),
            errore=("errore", "mean"), errore_rendimento=("errore_rendimento", "mean"),
            forma=("forma", "mean"), direzione21=("direzione21", "mean"),
            errore_vol=("errore_vol", "mean"), persistenza_vol=("persistenza_vol", "mean"),
            prima=("origine", "min"), ultima=("origine", "max"), ultimo_esito=("fine", "max")).assign(mercato=m))
        baseline = d[d.metodo == "storico"].copy()
        with zipfile.ZipFile(HERE.parent/"u98"/"risultati"/f"dettaglio_{m}.zip") as z:
            fn = "conf98/origini.csv.gz"
            old = pd.read_csv(z.open(fn), compression="gzip").query('metodo == "storico_totale"')
        for col in ["origine", "fine", "famiglie", "errore", "errore_rendimento", "forma", "direzione21"]:
            before = "errore_forma" if col == "forma" else col
            np.testing.assert_array_equal(baseline[col].to_numpy(), old[before].to_numpy())
        checks.append((m, "concordanza_U98", len(old)))
        checks.extend(audit_prefix(m, full, short, ["impronte.csv", "origini.csv.gz", "svolte.csv.gz"]))
        f = read(full, m, "svolte.csv.gz")
        for (model, label), g in f.groupby(["metodo", "forma"]):
            tp, signaled, actual = g.corrette.sum(), g.segnalate.sum(), g.casi.sum()
            turns.append((m, model, label, actual, signaled, tp, tp/actual,
                          tp/signaled if signaled else np.nan, (signaled-tp)/g.totale.sum()))
        persistence = baseline.assign(metodo="persistenza21", errore_vol=baseline.persistenza_vol)
        mix = baseline.assign(metodo="miscela", errore_vol=baseline.miscela_vol)
        expanded = pd.concat([d, persistence, mix], ignore_index=True)
        pairs = [(vol, "storico"), ("ciclo_affini", "ciclo_proprio"), ("ciclo_proprio", vol), ("ciclo_affini", "storico")]
        for pair in PAIRS:
            pairs.extend([(f"{pair}_cos", vol), (f"{pair}_fase", f"{pair}_cos"), (f"{pair}_fase", "storico")])
        for a, b in [("storico", "persistenza21"), (vol, "persistenza21"), ("miscela", "persistenza21"), (vol, "miscela"), *pairs]:
            for measure in (["errore_vol"] if b in {"persistenza21", "miscela"} else ["errore", "forma", "errore_vol"]):
                contrasts.append((m, measure, a, b, *paired(expanded, measure, a, b)))
            for year, g in expanded.groupby(expanded.origine.str[:4]):
                w = g.groupby("metodo").mean(numeric_only=True)
                annual.append((m, year, a, b, (1-w.loc[a, "errore"]/w.loc[b, "errore"]) if b not in {"persistenza21", "miscela"} else np.nan,
                               1-w.loc[a, "errore_vol"]/w.loc[b, "errore_vol"]))
        tickers = read(full, m, "ticker.csv.gz")
        for a,b in pairs:
            left = tickers[tickers.metodo == a].set_index("ticker")
            right = tickers[tickers.metodo == b].set_index("ticker").reindex(left.index)
            np.testing.assert_array_equal(left.date, right.date)
            enough = left.date >= 24
            if (left.attive == right.attive).all():
                # Active rows coincide for the nested contrasts with a common training mask.
                enough_active = left.attive >= 24
                gain_active = 1 - left.somma_errori_attivi[enough_active]/right.somma_errori_attivi[enough_active]
            else:
                gain_active = pd.Series(dtype=float)
            g = 1-left.somma_errori[enough]/right.somma_errori[enough]
            dispersion.append((m, a, b, len(g), (g>0).mean(), g.median(), len(gain_active),
                               (gain_active>0).mean(), gain_active.median()))
        with zipfile.ZipFile(out/f"dettaglio_{m}.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for file in sorted((full/m).glob("*")):
                z.write(file, file.name)
    pd.concat(stats).to_csv(out/"conferma.csv", index=False, float_format="%.12g")
    for name, result, cols in [
        ("confronti", contrasts, "mercato misura modello controllo riduzione inf95 sup95"),
        ("per_anno", annual, "mercato anno modello controllo riduzione_percorso riduzione_vol"),
        ("svolte", turns, "mercato modello forma casi segnalate corrette richiamo precisione falsi_per_episodio"),
        ("dispersione", dispersion, "mercato modello controllo ticker quota_migliori mediana ticker_attivi quota_migliori_attivi mediana_attivi"),
        ("verifiche", checks, "mercato verifica righe")]:
        pd.DataFrame(result, columns=cols.split()).to_csv(out/f"{name}.csv", index=False, float_format="%.12g")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["vol", "periodi", "valuta"])
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--prefisso", type=Path)
    a = p.parse_args()
    a.out.mkdir(exist_ok=True, parents=True)
    if a.stage == "valuta":
        evaluate(a.root, a.prefisso, a.out)
    else:
        select(a.stage, a.root, a.out)
