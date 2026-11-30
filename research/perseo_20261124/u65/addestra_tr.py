"""Confronto fra tre obiettivi/pesi di fit su una sola rosa di famiglie locali."""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "u64" / "results"
RESULTS = HERE / "results"
sys.path.insert(0, str(HERE.parent / "u64"))
from ranking_tr import signals

MODELS = ("FAMIGLIE", "PESO_CLONI", "QUARTILE")
JULY = pd.Timestamp("2026-07-01")
ASOF = pd.Timestamp("2026-11-13")
FEATURES = ["momentum21","momentum63","momentum126","vol63","drawdown63"]
METRICS = ["hits2","percentile2","correlazione","hits10","rendimento2"]


def rebuild_counts(price_path, panel):
    with np.load(price_path) as source:
        dates = pd.DatetimeIndex(source["dates"])
        names, prices = source["names"], source["close"]
    registry = pd.read_csv(REFERENCE / "CATALOGO_TR.csv").set_index("isin",verify_integrity=True)
    family_names = panel["families"]
    codes = pd.Index(family_names).get_indexer(registry.loc[names,"family"])
    assert (codes >= 0).all() and len(set(names)) == len(names)
    np.testing.assert_array_equal(names,panel["isin"])
    counts = []
    for t, known in enumerate(panel["known"]):
        _, good = signals(prices, dates.get_loc(pd.Timestamp(known)))
        n = np.bincount(codes[good],minlength=len(family_names))
        rep = panel["representative"][t]
        present = rep >= 0
        np.testing.assert_array_equal(n > 0, present)
        assert good[rep[present]].all()
        counts.append(n)
    counts = np.asarray(counts)
    assert counts.max() <= np.iinfo(np.uint16).max
    np.savez_compressed(RESULTS / "NUMERO_CLASSI.npz",counts=counts.astype(np.uint16),
                        dates=panel["dates"],families=family_names)


def monthly_moments(xs, y, counts, model):
    grams, gradients = [], []
    for x, realized, n in zip(xs,y,counts,strict=True):
        observed = (n>0) & np.isfinite(realized)
        features = x[observed]
        target = (rankdata(realized[observed])-.5)/observed.sum()
        if model == "QUARTILE":
            target = (target >= .75).astype(float)
        weights = n[observed].astype(float) if model=="PESO_CLONI" else np.ones(target.size)
        weights /= weights.sum()
        features = features - weights @ features
        target = target - weights @ target
        grams.append(features.T @ (weights[:,None] * features))
        gradients.append(features.T @ (weights * target))
    return np.stack(grams), np.stack(gradients)


def coefficients(grams, gradients, mature):
    return np.linalg.solve(grams[mature].mean(axis=0) + .02*np.eye(len(FEATURES)),
                           gradients[mature].mean(axis=0))


def metrics(scores, order, realized):
    measured = np.isfinite(scores) & np.isfinite(realized)
    actual = np.full(len(scores),np.nan)
    actual[measured] = (rankdata(realized[measured])-.5)/measured.sum()
    corr = np.corrcoef(rankdata(scores[measured]),actual[measured])[0,1]
    pct2 = actual[order[:2]]
    pct10 = actual[order[:10]]
    return dict(esiti=int(measured.sum()),hits2=np.mean(pct2>=.75) if np.isfinite(pct2).all() else np.nan,
                percentile2=pct2.mean(),correlazione=corr,
                hits10=np.mean(pct10>=.75) if np.isfinite(pct10).all() else np.nan,
                rendimento2=np.expm1(realized[order[:2]]).mean(),
                percentile_A=pct2[0], percentile_B=pct2[1])


def evaluate(panel, counts):
    dates, ends, known = [pd.DatetimeIndex(panel[k]) for k in ("dates","end","known")]
    families, isin = panel["families"],panel["isin"]
    reps, y = panel["representative"],panel["y"]
    assert list(panel["features"][:5]) == FEATURES
    x = panel["x"][:,:,:5].astype(float)
    assert np.array_equal(counts>0,reps>=0)
    assert np.array_equal(np.isfinite(x).all(axis=2),reps>=0)
    coverage = pd.DataFrame(dict(data=dates,famiglie=(counts>0).sum(axis=1),isin=counts.sum(axis=1),
                                 esiti=np.isfinite(y[:,:,0]).sum(axis=1),massimo_isin_famiglia=counts.max(axis=1)))
    fits,rows = [],[]
    first_july = np.flatnonzero(dates>=JULY)[0]
    for model in MODELS:
        grams, gradients = monthly_moments(x,y[:,:,0],counts,model)
        for t in range(len(dates)+1):
            final = t==len(dates)
            cutoff = ASOF if final else min(known[t],known[first_july])
            mature = np.flatnonzero(ends<cutoff)
            if len(mature)<24:
                continue
            w = coefficients(grams,gradients,mature)
            fits.append(dict(data=ASOF if final else dates[t],ultimo=final,modello=model,
                             limite=cutoff,mesi_fit=len(mature),ultimo_esito=ends[mature[-1]],
                             **dict(zip(FEATURES,w,strict=True))))
            if final:
                continue
            scores = x[t] @ w
            eligible = np.flatnonzero(np.isfinite(scores))
            order = eligible[np.lexsort((families[eligible],-scores[eligible]))]
            a,b = order[:2]
            assert len(set(reps[t,eligible]))==len(eligible)
            assert families[a]!=families[b] and reps[t,a]!=reps[t,b] and known[t]<dates[t]<ends[t]
            for lag in (0,1):
                rows.append(dict(data=dates[t],fine=ends[t],segnale=known[t],periodo="STORIA" if dates[t]<JULY else "LUG_OTT",
                    modello=model,ritardo=lag,candidati=len(order),A=isin[reps[t,a]],B=isin[reps[t,b]],
                    famiglia_A=families[a],famiglia_B=families[b],**metrics(scores,order,y[t,:,lag])))
    return pd.DataFrame(rows),pd.DataFrame(fits),coverage


def differences(events, contrasts=(("FAMIGLIE","PESO_CLONI"),("QUARTILE","FAMIGLIE"))):
    results = []
    for (period,lag),group in events.groupby(["periodo","ritardo"]):
        for experiment,reference in contrasts:
            arms = group.pivot(index="data",columns="modello",values=METRICS)
            for metric in METRICS:
                paired = arms[metric][[experiment,reference]].dropna()
                delta = (paired[experiment]-paired[reference]).to_numpy()
                n = len(delta)
                low,high = np.nan,np.nan
                if n>=24:
                    rng = np.random.default_rng(6501)
                    starts = rng.integers(n,size=(5000,(n+5)//6))
                    blocks = (starts[:,:,None] + np.arange(6))%n
                    low,high=np.quantile(delta[blocks.reshape(5000,-1)[:,:n]].mean(axis=1),[.025,.975])
                results.append(dict(periodo=period,ritardo=lag,modello=experiment,riferimento=reference,
                    metrica=metric,mesi=n,livello=paired[experiment].mean(),livello_rif=paired[reference].mean(),
                    differenza=delta.mean(),ic_basso=low,ic_alto=high,
                    mesi_meglio=(delta>1e-12).sum(),mesi_peggio=(delta< -1e-12).sum()))
    return pd.DataFrame(results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prezzi",type=Path,help="Ricostruisce anche i conteggi degli ISIN eleggibili.")
    args=parser.parse_args()
    RESULTS.mkdir(exist_ok=True)
    with np.load(REFERENCE / "PANNELLO_MENSILE.npz") as source:
        panel = dict(source)
    if args.prezzi:
        rebuild_counts(args.prezzi,panel)
    with np.load(RESULTS / "NUMERO_CLASSI.npz") as saved:
        for key in ("dates","families"):
            np.testing.assert_array_equal(saved[key],panel[key])
        counts=saved["counts"]
    events,fits,coverage=evaluate(panel,counts)
    for name,frame in [("MESI",events),("FIT",fits),("COPERTURA",coverage),("CONFRONTI",differences(events))]:
        frame.to_csv(RESULTS/(name+".csv"),index=False,float_format="%.12g")


if __name__=="__main__":
    main()
