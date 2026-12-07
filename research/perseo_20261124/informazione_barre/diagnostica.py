"""Diagnostiche descrittive separate dai 48 confronti registrati."""
from zipfile import ZipFile
import numpy as np
import pandas as pd
from estrai import OUT,PROJECT,KEY,MODELS,load_csv,save


def run():
    comparisons=[];tails=[]
    pred=load_csv(OUT/"previsioni_full.csv.gz")
    with ZipFile(PROJECT/"previsione_sfida/probabilita_decili.zip") as arc,arc.open("previsioni_decili_full.csv.gz") as f:
        truth=pd.read_csv(f,compression="gzip",usecols=KEY+["lower"],parse_dates=["date"])
    pred=pred.merge(truth,on=KEY,validate="one_to_one")
    for (m,date),g in pred.groupby(["market","date"]):
        b=g.BASE.rank(pct=True)
        for label,valid in [("alto",b>.8),("basso",b<=.2)]:
            s=g.loc[valid].dropna(subset=["upper","lower"])
            if len(s): tails.append(dict(market=m,date=date,group=label,n=len(s),winner=s.upper.mean(),loser=s.lower.mean()))
    for m in ["USA","EU","TR"]:
        g=load_csv(OUT/f"segnali_barre_{m}.csv")
        ep=load_csv(PROJECT/f"valore_marginale/risultati/episodi_{m}_full.csv")
        panel=g[g.available & g.BASE.ne(g.old)].merge(ep[["date","old","new","y"]],on=["date","old"],validate="one_to_one")
        assert (panel.proposta==panel.new).all()
        panel=panel[panel.y.notna()].copy()
        for rule in list(MODELS)[1:]:
            keep=panel[rule]!=panel.old
            k=keep.groupby(panel.date.dt.year).sum()
            avg=panel.y.groupby(panel.date.dt.year).mean()
            expected=(k*avg).sum()/k.sum() if k.sum() else np.nan
            obs=panel.loc[keep,"y"].mean()
            comparisons.append(dict(market=m,method=rule,base_observed=len(panel),accepted=int(keep.sum()),
                         hits=int((panel.loc[keep,"y"]>0).sum()),mean_accepted=obs,
                         mean_rejected=panel.loc[~keep,"y"].mean(),mean_equal_count_year=expected,
                         gain_vs_equal_count_year=obs-expected))
    save(pd.DataFrame(comparisons),OUT/"selezione_a_pari_numero.csv")
    save(pd.DataFrame(tails),OUT/"code_per_piano.csv")


if __name__=="__main__":
    run()
