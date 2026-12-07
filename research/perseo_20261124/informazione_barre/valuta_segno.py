"""Conserva i 48 contrasti primari ed estende la correzione ai dodici nuovi."""
import numpy as np
import pandas as pd
from estrai import OUT,load_csv,save
from valuta_barre import MARKETS,VARIANTS,periods,joint
from episodi import rotations
from segno import RULES


def run():
    primary=load_csv(OUT/"metriche_per_piano.csv")
    pm=load_csv(OUT/"mensili.csv").query("bps==15 and lag==0")
    groups={}
    for m in MARKETS:
        s=primary[primary.market.eq(m)]
        v=pm[pm.market.eq(m)].set_index("date")
        for rule in VARIANTS:
            for metric in ("brier","ic"):
                wide=s.pivot(index="date",columns="method",values=metric)
                groups[metric,m,rule,"BASE"]=(wide[rule]-wide.BASE).dropna()
            for ref in ("U109","BASE"):groups["log_mensile",m,rule,ref]=v[rule]-v[ref]
    d=load_csv(OUT/"segno_full.csv.gz")
    preds=[];summary=[];economic=[];signals=[]
    for (m,date),g in d.groupby(["market","date"]):
        g=g.dropna(subset=["upper","lower"])
        if g.empty:continue
        for rule in RULES:
            q=g[rule]
            mass=g.upper+g.lower
            sign=(g.upper*(1-q)**2+g.lower*q**2).sum()/mass.sum()
            preds.append(dict(market=m,date=date,method=rule,sign=sign,upper=((g.upper-g.e*q)**2).mean()))
    scores=pd.DataFrame(preds)
    for m in MARKETS:
        zz=scores[scores.market.eq(m)]
        for metric in ("sign","upper"):
            wide=zz.pivot(index="date",columns="method",values=metric)
            groups["segno_"+metric,m,"QNUOVE","QBASE"]=wide.QNUOVE-wide.QBASE
            for phase,t in periods(wide.reset_index()):
                summary.append(dict(market=m,phase=phase,metric=metric,plans=len(t),
                               baseline=t.QBASE.mean(),new=t.QNUOVE.mean(),gain=1-t.QNUOVE.mean()/t.QBASE.mean()))
        nav=load_csv(OUT/f"nav_segno_{m}.csv.gz")
        clock=rotations("selezione_regionale.csv",m).index
        decisions=load_csv(OUT/f"segnali_segno_{m}.csv")
        active=decisions[decisions.available & decisions.proposta.ne(decisions.old)]
        signals.append(dict(market=m,proposed=len(active),base=active.QBASE.ne(active.old).sum(),
                  new=active.QNUOVE.ne(active.old).sum(),changed=active.QBASE.ne(active.QNUOVE).sum()))
        for (fee,lag),g in nav.groupby(["bps","lag"]):
            curves=g.pivot(index="date",columns="method",values="nav")
            cc=curves.reindex(clock)
            assert cc.notna().all().all() and len(cc)==83
            r=np.log(cc.shift(-1)/cc).iloc[:-1]
            if (fee,lag)==(15,0):
                for ref in ("U109","QBASE"):groups["log_mensile",m,"QNUOVE",ref]=r.QNUOVE-r[ref]
            r["end"]=clock[1:]
            for phase,t in periods(r.rename_axis("date").reset_index()):
                years=(t.end-t.date).dt.days.sum()/365.2425
                ann=np.expm1(t[curves.columns].sum()/years)
                economic.append(dict(market=m,bps=fee,lag=lag,phase=phase,n=len(t),**ann.to_dict(),
                                     dd_new=(curves.QNUOVE/curves.QNUOVE.cummax()-1).min() if phase=="intero" else np.nan))
    ci=joint(groups,60)
    old=load_csv(OUT/"intervalli_48.csv")
    labels=["tipo","market","method","base"]
    check=ci.merge(old,on=labels,validate="one_to_one")
    assert len(check)==48
    np.testing.assert_allclose(check.delta_x,check.delta_y,atol=1e-14)
    for name,data in [("intervalli_60",ci),("scenari_segno",pd.DataFrame(economic)),("metriche_segno",pd.DataFrame(summary)),
                      ("piani_segno",scores),("cambi_segno",pd.DataFrame(signals))]:save(data,OUT/(name+".csv"))


if __name__=="__main__":
    run()
