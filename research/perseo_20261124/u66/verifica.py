"""Verifiche indipendenti di apprendimento locale, scelte e misure appaiate."""
import argparse
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge

from selezione import REFERENCE, RESULTS


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def audit(prices):
    with np.load(REFERENCE/"PANNELLO_MENSILE.npz") as p:
        x=p["x"][:,:,:5].astype(float)
        y=p["y"]
        dates,ends,known=[pd.DatetimeIndex(p[k]) for k in ("dates","end","known")]
        family,ids,rep=p["families"],p["isin"],p["representative"]
    registry=pd.read_csv(REFERENCE/"CATALOGO_TR.csv").set_index("isin",verify_integrity=True)
    for row in rep:
        valid=row>=0
        np.testing.assert_array_equal(registry.loc[ids[row[valid]],"family"].to_numpy(),family[valid])
        assert len(set(row[valid]))==valid.sum()
    with np.load(RESULTS/"NOVEMBRE.npz") as p:
        november={"x":p["x"],"y":p["y"],"representative":p["representative"]}
    events=pd.read_csv(RESULTS/"SCELTE.csv")
    curves=pd.read_csv(RESULTS/"SCELTE_CURVA.csv")
    fits=pd.read_csv(RESULTS/"FIT_CURVA.csv",parse_dates=["data","cutoff","ultimo_esito"])
    old=pd.read_csv(REFERENCE.parent.parent/"u65/results/MESI.csv")
    for frame in [events,curves[curves.periodo.ne("NOV_PARZIALE")]]:
        conditions=frame[frame.modello.eq("BASE")].sort_values(["data","ritardo"])
        prior=old[old.modello.eq("FAMIGLIE")].sort_values(["data","ritardo"])
        np.testing.assert_array_equal(conditions[["data","ritardo","A","B"]],prior[["data","ritardo","A","B"]])
        np.testing.assert_allclose(conditions.rendimento,prior.rendimento2,equal_nan=True,atol=1e-10)
    for df in [events,curves]:
        for (day,lag),group in df.groupby(["data","ritardo"]):
            if day=="2026-11-02":
                raw=november["y"]
                row=november["representative"]
            else:
                i=dates.get_loc(day)
                raw=y[i,:,lag]
                row=rep[i]
            valid=row>=0
            key=pd.Series(np.flatnonzero(valid),index=ids[row[valid]])
            v=pd.Series(raw).where(valid)
            rank=(v.rank()-.5)/v.count()
            for s in group.itertuples():
                ix=key.loc[[s.A,s.B]].to_numpy()
                assert ix[0]!=ix[1]
                pair=rank.iloc[ix].to_numpy()
                np.testing.assert_allclose(pair,[s.percentile_A,s.percentile_B],equal_nan=True,atol=1e-10)
                np.testing.assert_allclose(np.expm1(raw[ix]).mean(),s.rendimento,equal_nan=True,atol=1e-10)
    for k in fits.itertuples():
        expected=min(known[dates.get_loc(k.data)],known[dates.get_loc("2026-07-01")]) if k.data in dates else pd.Timestamp("2026-10-30")
        assert k.cutoff==expected
        train=np.flatnonzero(ends<k.cutoff)
        assert k.n_mesi==len(train) and ends[train[-1]]==k.ultimo_esito<k.cutoff<k.data
        if k.modello!="CURVA" or k.data.strftime("%Y-%m-%d") not in {"2021-10-01","2026-07-01","2026-11-02"}:
            continue
        sx,sy,sw=[],[],[]
        for i in train:
            valid=np.isfinite(y[i,:,0]) & (rep[i]>=0)
            raw=x[i,valid]
            vals=np.hstack([raw]+[2*(raw-knot).clip(min=0) for knot in (-.25,0,.25)])
            target=pd.Series(y[i,valid,0]).rank().to_numpy()/len(raw)
            sx.append(vals-vals.mean(axis=0))
            sy.append(target-target.mean())
            sw.append(np.full(len(vals),1/(len(vals)*len(train))))
        coef=Ridge(alpha=.02,fit_intercept=False).fit(np.vstack(sx),np.concatenate(sy),sample_weight=np.concatenate(sw)).coef_
        np.testing.assert_allclose(coef,[getattr(k,"w"+str(j)) for j in range(len(coef))],atol=1e-10)
    corr=pd.read_csv(RESULTS/"CORRELAZIONI.csv")
    if prices:
        with np.load(prices) as p:
            daily=pd.DatetimeIndex(p["dates"])
            closes=p["close"]
            ids_daily=pd.Index(p["names"])
        for day,g in corr.groupby("data"):
            j=daily.get_loc(known[dates.get_loc(day)])
            for s in g.itertuples():
                ix=ids_daily.get_indexer([s.A,s.candidato])
                r=pd.DataFrame(np.log(closes[j-63:j+1,ix])).diff().dropna()
                assert len(r)==s.osservazioni
                answer=r.corr().iloc[0,1] if len(r)>=50 else np.nan
                np.testing.assert_allclose(answer,s.correlazione,equal_nan=True,atol=1e-10)
    for df,path in [(events,"CONFRONTI"),(curves,"CONFRONTI_CURVA")]:
        table=pd.read_csv(RESULTS/(path+".csv"))
        for s in table[table.metrica.eq("saldo")].itertuples():
            rows=df[df.ritardo.eq(s.ritardo)&df.periodo.eq(s.periodo)]
            a=rows[rows.modello.eq(s.modello)].set_index("data")
            b=rows[rows.modello.eq("BASE")].set_index("data")
            common=a.completo & b.completo
            observed=(a.loc[common,"vincenti"]-a.loc[common,"peggiori"])-(b.loc[common,"vincenti"]-b.loc[common,"peggiori"])
            assert len(observed)==s.mesi_appaiati
            np.testing.assert_allclose(observed.mean(),s.delta,atol=1e-10)
    data=dict(catalogo_famiglie=len(family),parita_U65=True,duplicati_famiglia_mese=0,duplicati_AB=0,
              scelte_complete_e_parziali_controllate=len(events)+len(curves),
              regressioni_indipendenti_curva=3,correlazioni_archiviate=len(corr),
              pannello_sha256=digest(REFERENCE/"PANNELLO_MENSILE.npz"))
    if prices:
        data["correlazioni_ricalcolate_da_prezzi"]=len(corr)
    path=RESULTS/"QA.json"
    if not prices and path.exists():
        previous=json.loads(path.read_text())
        if "correlazioni_ricalcolate_da_prezzi" in previous:
            data["correlazioni_ricalcolate_da_prezzi"]=previous["correlazioni_ricalcolate_da_prezzi"]
    path.write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps(data))


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--prezzi",type=Path)
    audit(cli.parse_args().prezzi)
