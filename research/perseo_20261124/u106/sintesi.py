"""Paired statistics, individual years, best-year omissions and U105 training diagnostics."""
from pathlib import Path
import sys
import argparse

import numpy as np
import pandas as pd

PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT/"u103"))
from confronta import metrics, paired_interval


def summary(out):
    sums,years,skips,mechanism = [],[],[],[]
    for m in ["USA","EU","TR"]:
        d=pd.read_csv(out/f"mesi_{m}.csv",parse_dates=["origine","fine"])
        hist=pd.read_csv(out/f"storico_{m}.csv",parse_dates=["origine","maturazione"])
        start=d.origine.min()
        for period,g in [("maturi_al_2020",hist[hist.maturazione<start]),("origini_dal_2020",hist[hist.origine>=start]),("tutti",hist)]:
            if len(g):
                gram=g.denominatore.mean()
                rhs=g.numeratore.mean()
                mechanism.append(dict(mercato=m,periodo=period,mesi=len(g),momento_medio=rhs,forza_quadratica_media=gram,
                                      beta_libero=rhs/gram,beta_ridge=rhs/(gram+.10),coppie=g.coppie.sum()))
        for model in ["U106","solo_vincitori","U106_60m"]:
            candidate=d[d.modello==model].set_index(["origine","fine"]).sort_index()
            old=pd.read_csv(PROJECT/f"u104/risultati/mesi_{m}.csv",parse_dates=["origine","fine"])
            for name in (["U103","U105","U100","U104","U106"] if model=="U106_60m" else ["U103","U105","U100","U104"]):
                source=d if name in ["U103","U105","U106"] else old
                ref=source[source.modello==name].set_index(["origine","fine"]).sort_index()
                assert ref.index.equals(candidate.index)
                pairs=pd.DataFrame(index=ref.index)
                for col in ["quota","netto"]:
                    pairs[col+"_U100"],pairs[col+"_U103"]=ref[col],candidate[col]
                pairs["giorni"]=(pairs.index.get_level_values("fine")-pairs.index.get_level_values("origine")).days
                pairs["anno"]=pairs.index.get_level_values("origine").year
                def stats(part,ci=False):
                    row=metrics(part)
                    if ci:
                        row.update(paired_interval(part))
                    row={k.replace("_U100","_base").replace("_U103","_variante"):v for k,v in row.items()}
                    ix=part.index
                    return dict(mercato=m,variante=model,riferimento=name,**row,
                                top_base=ref.loc[ix,"top"].sum(),top_variante=candidate.loc[ix,"top"].sum(),
                                bottom_base=ref.loc[ix,"bottom"].sum(),bottom_variante=candidate.loc[ix,"bottom"].sum(),
                                quota_bottom_base=ref.loc[ix,"quota_bottom"].mean(),quota_bottom_variante=candidate.loc[ix,"quota_bottom"].mean(),
                                sostituzioni_vs_U103=candidate.loc[ix,"swaps"].sum(),posizioni=candidate.loc[ix,"k"].sum())
                individual=[]
                for year,g in pairs.groupby("anno"):
                    individual.append(dict(anno=year,**stats(g)))
                    skips.append(dict(anno_escluso=year,**stats(pairs[pairs.anno!=year])))
                years.extend(individual)
                best=max(individual,key=lambda row:row["totale_netto_variante"])["anno"]
                for label,g in [("intero",pairs),("2020_2023",pairs[pairs.anno<=2023]),("2024_2026",pairs[pairs.anno>=2024]),
                                ("senza_anno_migliore",pairs[pairs.anno!=best])]:
                    sums.append(dict(periodo=label,anno_escluso=best if label=="senza_anno_migliore" else "",
                                     **stats(g,label=="intero")))
    for name,rows in [("sintesi",sums),("annuali",years),("esclusioni",skips),("apprendimento_u105",mechanism)]:
        pd.DataFrame(rows).to_csv(out/f"{name}.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    summary(p.parse_args().out)
