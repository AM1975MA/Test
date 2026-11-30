"""Verifica indipendente dei fit e diagnostica descrittiva delle code dei rendimenti."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.linear_model import Ridge

HERE = Path(__file__).resolve().parent
REF = HERE.parent / "u64" / "results"
OUT = HERE / "results"
FEATURES = ["momentum21","momentum63","momentum126","vol63","drawdown63"]


def independent_fit(x, returns, n, months, method):
    design, targets, weights = [],[],[]
    for t in months:
        good = np.isfinite(returns[t]) & (n[t]>0)
        vals = x[t,good]
        pct = (rankdata(returns[t,good])-.5)/len(vals)
        target = (pct>=.75).astype(float) if method=="QUARTILE" else pct
        mass = n[t,good].astype(float) if method=="PESO_CLONI" else np.ones(len(vals))
        mass /= mass.sum()
        design.append(vals-np.average(vals,axis=0,weights=mass))
        targets.append(target-np.average(target,weights=mass))
        weights.append(mass/len(months))
    fitted = Ridge(alpha=.02,fit_intercept=False,solver="cholesky").fit(
        np.vstack(design),np.concatenate(targets),sample_weight=np.concatenate(weights))
    return fitted.coef_


def run():
    with np.load(REF/"PANNELLO_MENSILE.npz") as z:
        families, ids, rep = z["families"],z["isin"],z["representative"]
        x, y = z["x"][:,:,:5].astype(float),z["y"]
        dates,ends,known = [pd.DatetimeIndex(z[k]) for k in ("dates","end","known")]
    with np.load(OUT/"NUMERO_CLASSI.npz") as z:
        n=z["counts"]
    assert np.array_equal(n>0,rep>=0)
    registry = pd.read_csv(REF/"CATALOGO_TR.csv").set_index("isin",verify_integrity=True)
    for row in rep:
        active = row>=0
        np.testing.assert_array_equal(registry.loc[ids[row[active]],"family"].to_numpy(),families[active])
        assert len(set(row[active]))==active.sum()
    events = pd.read_csv(OUT/"MESI.csv",parse_dates=["data"])
    fits = pd.read_csv(OUT/"FIT.csv",parse_dates=["data","ultimo_esito","limite"])
    u64 = pd.read_csv(REF/"SCELTE.csv",parse_dates=["date"])
    saved = events[events.modello.eq("FAMIGLIE")].sort_values(["data","ritardo"])
    base = u64[u64.model.eq("LOCALE_BASE")].sort_values(["date","lag"])
    np.testing.assert_array_equal(saved.data,base.date)
    np.testing.assert_array_equal(saved[["A","B"]],base[["A","B"]])
    np.testing.assert_allclose(saved.rendimento2,base.ret,atol=1e-10,equal_nan=True)
    july = pd.Timestamp("2026-07-01")
    freeze=known[dates.get_loc(july)]
    landmarks = {fits.data.min(),july,fits.loc[~fits.ultimo,"data"].max(),fits.data.max()}
    refits=0
    for f in fits.itertuples():
        cutoff = f.data if f.ultimo else min(known[dates.get_loc(f.data)],freeze)
        used = np.flatnonzero(ends<cutoff)
        assert f.limite==cutoff and f.ultimo_esito==ends[used[-1]] and f.mesi_fit==len(used)
        if f.data in landmarks:
            w = independent_fit(x,y[:,:,0],n,used,f.modello)
            np.testing.assert_allclose(w,[getattr(f,k) for k in FEATURES],atol=1e-10)
            refits+=1
    keyfits = fits[~fits.ultimo].set_index(["data","modello"])
    diagnostic=[]
    for date, tests in events.groupby("data"):
        t=dates.get_loc(date)
        eligible=np.flatnonzero(n[t]>0)
        ids_to_family = dict(zip(ids[rep[t,eligible]],eligible,strict=True))
        for test in tests.itertuples():
            first,second = ids_to_family[test.A],ids_to_family[test.B]
            assert first!=second
            weights = keyfits.loc[(date,test.modello),FEATURES].to_numpy(dtype=float)
            score=x[t,eligible,:] @ weights
            predicted=eligible[np.lexsort((families[eligible],-score))]
            assert (predicted[0],predicted[1])==(first,second)
            values=pd.Series(y[t,:,test.ritardo])
            pct=(values.rank()-.5)/values.count()
            selected=pct.iloc[[first,second]]
            hit=float(selected.ge(.75).mean()) if selected.notna().all() else np.nan
            np.testing.assert_allclose(hit,test.hits2,equal_nan=True)
            np.testing.assert_allclose(selected.mean(skipna=False),test.percentile2,atol=1e-10,equal_nan=True)
        for lag in (0,1):
            values=pd.Series(y[t,:,lag])
            pct=(values.rank()-.5)/values.count()
            vol=x[t,eligible,FEATURES.index("vol63")]
            picks=eligible[np.lexsort((families[eligible],-vol))][:2]
            arms={"VOLATILITA_63":picks}
            for test in tests[tests.ritardo.eq(lag)].itertuples():
                arms[test.modello]=[ids_to_family[test.A],ids_to_family[test.B]]
            for label,idx in arms.items():
                pair=pct.iloc[idx]
                diagnostic.append(dict(data=date,periodo="STORIA" if date<july else "LUG_OTT",modello=label,ritardo=lag,
                    A=ids[rep[t,idx[0]]],B=ids[rep[t,idx[1]]],n=pair.count(),top=pair.ge(.75).sum(),
                    bottom=pair.lt(.25).sum(),percentile_vol63=(x[t,idx,3]+.5).mean(),
                    percentile_rendimento=pair.mean(skipna=False)))
    diag=pd.DataFrame(diagnostic)
    diag.to_csv(OUT/"CODE_MENSILI.csv",index=False,float_format="%.12g")
    statistics=(diag.groupby(["periodo","ritardo","modello"],as_index=False)
             .agg(valutabili=("n","sum"),quarto_migliore=("top","sum"),quarto_peggiore=("bottom","sum"),
                  percentile_vol63=("percentile_vol63","mean"),percentile_rendimento=("percentile_rendimento","mean")))
    statistics.to_csv(OUT/"CODE_SINTESI.csv",index=False,float_format="%.12g")
    with (REF/"PANNELLO_MENSILE.npz").open("rb") as f:
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    audit=dict(pannello_sha256=digest,mesi_pannello=len(n),righe_isin_mese=int(n.sum()),
               righe_famiglia_mese=int((n>0).sum()),esiti_maturi=int(np.isfinite(y[:,:,0]).sum()),
               modelli=sorted(events.modello.unique()),decisioni_verificate=len(events)//2,
               fit_indipendenti=refits,parita_base_U64=True,duplicati_famiglia_mese=0,duplicati_AB=0)
    (OUT/"QA.json").write_text(json.dumps(audit,indent=2)+"\n")
    print(statistics[statistics.ritardo.eq(0)].to_string(index=False))


if __name__=="__main__":
    run()
