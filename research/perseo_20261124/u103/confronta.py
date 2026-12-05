"""Summarise matched monthly winners and identical-cost accounts, including every year omission."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

MODELS = ["U100","U103"]


def metrics(data):
    result = {"mesi":len(data), "giorni":int(data.giorni.sum())}
    for model in MODELS:
        logs = np.log1p(data["netto_"+model])
        result["quota_"+model] = data["quota_"+model].mean()
        result["totale_netto_"+model] = np.expm1(logs.sum())
        result["cagr_"+model] = np.expm1(logs.sum()*365.2425/result["giorni"])
    for k in ["quota","cagr","totale_netto"]:
        result["delta_"+k] = result[k+"_U103"]-result[k+"_U100"]
    return result


def paired_interval(data):
    n = len(data)
    rng = np.random.default_rng(103)
    idx = (rng.integers(0,n,(10000,(n+2)//3,1)) + np.arange(3)) % n
    idx = idx.reshape(10000,-1)[:,:n]
    q = (data.quota_U103-data.quota_U100).to_numpy()[idx].mean(axis=1)
    days = data.giorni.to_numpy()[idx].sum(axis=1)
    c = [np.expm1(np.log1p(data["netto_"+m]).to_numpy()[idx].sum(axis=1)*365.2425/days) for m in MODELS]
    return dict(zip(["quota_inf95","quota_sup95","cagr_inf95","cagr_sup95"],
                    [*np.quantile(q,[.025,.975]), *np.quantile(c[1]-c[0],[.025,.975])]))



def usa_tails(result):
    scores = pd.concat([pd.read_csv(f) for f in sorted(result.glob("punteggi_USA_*.csv.gz"))])
    rows = []
    for day, g in scores[scores.fine.notna()].groupby("origine"):
        assert g.esito.notna().all()
        k = (len(g)+9)//10
        hi, lo = g.esito.nlargest(k).min(), g.esito.nsmallest(k).max()
        assert g.esito.eq(hi).sum()==1 and g.esito.eq(lo).sum()==1
        for model in MODELS:
            r = g.loc[g["scelto_"+model].eq(1),"esito"]
            rows.append(dict(origine=day, modello=model, selezioni=len(r), top=int(r.ge(hi).sum()),
                             bottom=int(r.le(lo).sum()), rialzi=r.clip(lower=0).mean(),
                             perdite=r.clip(upper=0).mean()))
    pd.DataFrame(rows).to_csv(result/"code_USA.csv",index=False,float_format="%.12g")


def report(result):
    usa_tails(result)
    tests, years, exclusions = [], [], []
    for market in ["EU","USA","TR"]:
        monthly = pd.read_csv(result/f"mesi_{market}.csv",parse_dates=["origine","fine"])
        w = monthly.pivot(index=["origine","fine"],columns="modello",values=["quota","netto"])
        w.columns = ["_".join(c) for c in w.columns]
        w = w.reset_index().sort_values("origine")
        assert len(w)==82 and np.array_equal(w.fine.iloc[:-1].values,w.origine.iloc[1:].values)
        w["giorni"] = (w.fine-w.origine).dt.days
        w["anno"] = w.origine.dt.year
        annual = pd.DataFrame([dict(anno=y,**metrics(g)) for y,g in w.groupby("anno")]).set_index("anno")
        years.append(annual.reset_index().assign(mercato=market))
        # Relative log wealth is additive: largest contribution to the whole-period gain.
        relative = np.log1p(annual.totale_netto_U103)-np.log1p(annual.totale_netto_U100)
        best = {"senza_miglior_anno_U103":int(annual.totale_netto_U103.idxmax()),
                "senza_massimo_vantaggio_netto":int(relative.idxmax()),
                "senza_massimo_vantaggio_vincitori":int((annual.delta_quota*annual.mesi).idxmax())}
        for name,g in [("intero",w),("verifica_2024_2026",w[w.anno>=2024])]:
            tests.append(dict(mercato=market,prova=name,anno_escluso="",**metrics(g),**paired_interval(g)))
        for name,y in best.items():
            tests.append(dict(mercato=market,prova=name,anno_escluso=y,**metrics(w[w.anno!=y])))
        for y in annual.index:
            exclusions.append(dict(mercato=market,anno_escluso=y,**metrics(w[w.anno!=y])))
    pd.DataFrame(tests).to_csv(result/"sintesi.csv",index=False,float_format="%.12g")
    pd.concat(years).to_csv(result/"annuali.csv",index=False,float_format="%.12g")
    pd.DataFrame(exclusions).to_csv(result/"esclusioni.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("result",type=Path)
    report(p.parse_args().result)
