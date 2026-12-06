"""Evaluate net compound growth, drawdown and implementation costs on the same calendar."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

from crescita import COST_RULE, REFERENCE
from confronta import paired_interval

ECONOMIC = {"USA":"U100","EU":REFERENCE,"TR":"U104"}


def segment_nav(path,months):
    blocks=[]
    for row in months.itertuples():
        daily=path.loc[(path.index>=row.origine)&(path.index<row.fine)]
        initial=path.loc[row.origine,"apertura"]
        end=path.loc[row.fine,"apertura"]
        vals=np.r_[initial,daily.nav.to_numpy(),end]
        log=np.diff(np.log(vals))
        assert np.isclose(np.expm1(log.sum()),row.netto,atol=2e-12)
        blocks.append(dict(origine=row.origine,serie=log,turnover=daily.turnover.sum(),commissioni=daily.costi.sum()))
    return pd.DataFrame(blocks).set_index("origine")


def measure(months,blocks):
    selected=blocks.loc[months.origine]
    path=np.r_[0,np.cumsum(np.concatenate(selected.serie.to_list()))]
    days=(months.fine-months.origine).dt.days.sum()
    net=months.netto.to_numpy()
    assert np.isclose(np.log1p(net).sum(),path[-1],atol=5e-12)
    dd=np.expm1(path-np.maximum.accumulate(path)).min()
    return dict(mesi=len(net),giorni=days,cagr=np.expm1(path[-1]*365.2425/days),totale=np.expm1(path[-1]),
                max_drawdown=dd,turnover_medio_mensile=selected.turnover.mean(),
                commissioni_medie_annue=selected.commissioni.sum()*365.2425/days,vincitori=months.quota.mean())


def summarize(work,out):
    summary,annual,omit,uncertainty=[],[],[],[]
    for m in ["USA","EU","TR"]:
        data=pd.read_csv(out/f"mesi_{m}.csv",parse_dates=["origine","fine"])
        paths=pd.read_csv(work/m/"nav.csv.gz",parse_dates=["data"])
        extra=out/f"mesi_conferma_{m}.csv"
        if extra.exists():
            data=pd.concat([data,pd.read_csv(extra,parse_dates=["origine","fine"])],ignore_index=True)
            paths=pd.concat([paths,pd.read_csv(work/m/"conferma/nav.csv.gz",parse_dates=["data"])],ignore_index=True)
        filters=[name for name in data.modello.unique() if name.endswith("_conferma")]
        per_model={mod:g.sort_values("origine") for mod,g in data.groupby("modello")}
        for mod in ["U107",COST_RULE,*filters]:
            g=per_model[mod]
            for ref in dict.fromkeys([ECONOMIC[m],REFERENCE,"U107",mod.removesuffix("_conferma")]):
                if mod==ref:
                    continue
                base=per_model[ref]
                w=pd.DataFrame(dict(giorni=(g.fine-g.origine).dt.days.to_numpy(),
                                    quota_U100=base.quota.to_numpy(),quota_U103=g.quota.to_numpy(),
                                    netto_U100=base.netto.to_numpy(),netto_U103=g.netto.to_numpy()))
                uncertainty.append(dict(mercato=m,variante=mod,base=ref,**paired_interval(w)))
        best={}
        for mod,g in per_model.items():
            yearly=g.groupby(g.origine.dt.year).netto.apply(lambda x:np.log1p(x).sum())
            best[mod]=int(yearly.idxmax())
        for mod,g in per_model.items():
            path=paths[paths.modello.eq(mod)].set_index("data").sort_index()
            chunks=segment_nav(path,g)
            year=g.origine.dt.year
            def entry(sub):
                return dict(mercato=m,modello=mod,**measure(sub,chunks))
            for y,part in g.groupby(year):
                annual.append(dict(anno=y,**entry(part)))
                omit.append(dict(anno_escluso=y,**entry(g[year!=y])))
            for label,part in [("intero",g),("2020_2023",g[year<=2023]),("2024_2026",g[year>=2024])]:
                summary.append(dict(periodo=label,anno_escluso="",**entry(part)))
            for variant in ["U107",COST_RULE,ECONOMIC[m],*filters]:
                summary.append(dict(periodo="senza_migliore_"+variant,anno_escluso=best[variant],**entry(g[year!=best[variant]])))
    for file,rows in [("sintesi",summary),("annuali",annual),("esclusioni",omit),("incertezza",uncertainty)]:
        pd.DataFrame(rows).to_csv(out/f"{file}.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("work",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    summarize(a.work,a.out)
