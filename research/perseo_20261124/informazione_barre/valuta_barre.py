"""Confronti appaiati per piano e conto. I mesi sono comuni nei 48 contrasti."""
from pathlib import Path
import sys
import warnings
import numpy as np
import pandas as pd
from estrai import OUT,PROJECT,PARENT,KEY,BASE,MODELS,NEW,load_csv,save
from episodi import rotations
sys.path.insert(0,str(PROJECT/"valore_marginale"))
from valuta import joint

MARKETS=("USA","EU","TR")
VARIANTS=list(MODELS)[1:]


def periods(d):
    return [("intero",d),("dal2024",d[d.date.dt.year>=2024]),("senza2025",d[d.date.dt.year!=2025])]


def verify():
    d=load_csv(OUT/"previsioni_full.csv.gz")
    f=load_csv(OUT/"variabili_full.csv.gz")
    d=d.merge(f[KEY+BASE+[k+"_raw" for k in NEW]],on=KEY,validate="one_to_one")
    groups={}; byplan=[];cov=[];diag=[]
    for (m,date),g in d.groupby(["market","date"]):
        g=g.sort_values("ticker").set_index("ticker")
        obs=g.dropna(subset=["upper","forward_return"])
        for feat in NEW:
            col=g[feat+"_raw"]
            cov.append(dict(market=m,date=date,feature=feat,total=len(g),valid=col.notna().sum()))
        if len(obs)<10: continue
        top={rule:g[rule].sort_values(ascending=False,kind="stable").head(3).index for rule in MODELS}
        complete=all(g.loc[names,"upper"].notna().all() for names in top.values())
        for rule in MODELS:
            pick=g.loc[top[rule],"upper"]
            byplan.append(dict(market=m,date=date,method=rule,n=len(obs),
                               brier=((obs[rule]-obs.upper)**2).mean(),ic=obs[rule].corr(obs.forward_return,method="spearman"),
                               top3=float((pick>0).any()) if complete else np.nan))
        # Descriptive conditional contrast: within quintiles of the baseline forecast,
        # compare the top vs bottom third of each feature; aggregate balanced bins.
        baseline_bin=np.minimum(4,np.ceil(g.BASE.rank(pct=True)*5).astype(int)-1)
        for feat in NEW:
            form=g.loc[g[feat+"_raw"].notna(),[feat+"_raw","upper","BASE"]].copy()
            form["bin"]=baseline_bin.reindex(form.index)
            form["resid"]=form.upper-form.BASE
            spreads=[]
            for _,sub in form.groupby("bin"):
                if len(sub)<6: continue
                rank=sub[feat+"_raw"].rank(pct=True)
                hi=sub.loc[rank>2/3,"resid"].mean()
                lo=sub.loc[rank<=1/3,"resid"].mean()
                if np.isfinite(hi+lo):spreads.append(hi-lo)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                corr=g[[feat+"_raw",*BASE]].corr(method="spearman").loc[feat+"_raw",BASE].abs().max()
            diag.append(dict(market=m,date=date,feature=feat,residual_top_bottom=np.mean(spreads) if spreads else np.nan,
                             max_abs_corr_base=corr))
    plans=pd.DataFrame(byplan)
    stats=[]
    for (m,rule),g in plans.groupby(["market","method"]):
        b=plans[(plans.market==m)&(plans.method=="BASE")].set_index("date").loc[g.date].reset_index()
        pair=g.set_index("date")[["brier","ic"]]-b.set_index("date")[["brier","ic"]]
        if rule!="BASE":
            for metric in pair:
                groups[metric,m,rule,"BASE"]=pair[metric].dropna()
        for phase,t in periods(g):
            base=b[b.date.isin(t.date)]
            stats.append(dict(market=m,method=rule,phase=phase,plans=len(t),observed=t.n.sum(),brier=t.brier.mean(),
                              brier_gain=1-t.brier.mean()/base.brier.mean(),ic=t.ic.mean(),ic_gain=t.ic.mean()-base.ic.mean(),
                              top3_plans=t.top3.count(),top3_hits=t.top3.sum()))
    save(plans,OUT/"metriche_per_piano.csv")
    save(pd.DataFrame(cov),OUT/"copertura.csv")
    save(pd.DataFrame(diag),OUT/"diagnostica_condizionale.csv")
    stats=pd.DataFrame(stats);save(stats,OUT/"metriche_predittive.csv")
    economic=[];monthly=[];switches=[]
    for m in MARKETS:
        s=load_csv(OUT/f"conti_barre_{m}.csv.gz")
        nav=load_csv(OUT/f"nav_barre_{m}.csv.gz")
        prev=load_csv(PARENT/f"nav_momenti_{m}.csv.gz")
        qsig=load_csv(OUT/f"segnali_barre_{m}.csv")
        active=qsig[qsig.available & qsig.old.ne(qsig.proposta)]
        for rule in MODELS:
            accept=active[rule]!=active.old
            switches.append(dict(market=m,method=rule,proposals=len(active),accepted=accept.sum(),
                                 different_base=active[rule].ne(active.BASE).sum()))
        clock=rotations("selezione_regionale.csv",m).index
        for (fee,lag),g in nav.groupby(["bps","lag"]):
            curves=g.pivot(index="date",columns="method",values="nav")
            parent=prev[(prev.bps==fee)&(prev.lag==lag)].pivot(index="date",columns="method",values="nav")
            np.testing.assert_allclose(curves.U109,parent.U109,rtol=0,atol=2e-6)
            curves["COMBINATO"]=parent.COMBINATO
            common=curves.reindex(clock)
            assert len(clock)==83 and common.notna().all().all()
            r=np.log(common.shift(-1)/common).iloc[:-1]
            if (fee,lag)==(15,0):
                for rule in VARIANTS:
                    for ref in ("U109","BASE"):groups["log_mensile",m,rule,ref]=r[rule]-r[ref]
            r["end"]=clock[1:]
            r.index.name="date";r=r.reset_index()
            monthly.append(r.assign(market=m,bps=fee,lag=lag))
            for phase,t in periods(r):
                years=(t.end-t.date).dt.days.sum()/365.2425
                ann=np.expm1(t[curves.columns].sum()/years)
                for rule,v in ann.items():
                    row=dict(market=m,method=rule,bps=fee,lag=lag,phase=phase,n=len(t),cagr=v,vs_U109=v-ann.U109,
                             vs_BASE=v-ann.BASE,vs_COMBINATO=v-ann.COMBINATO)
                    if phase=="intero":
                        row["maxdd"]=(curves[rule]/curves[rule].cummax()-1).min()
                        if rule!="COMBINATO":
                            actual=s[(s.bps==fee)&(s.lag==lag)&(s.phase=="full")&(s.method==rule)].iloc[0]
                            assert abs(actual.cagr-v)<1e-10
                            row["orders"],row["stops"]=actual.orders,actual.stops
                    economic.append(row)
    econ=pd.DataFrame(economic);ci=joint(groups,48)
    save(pd.concat(monthly),OUT/"mensili.csv");save(pd.DataFrame(switches),OUT/"cambi.csv")
    save(econ,OUT/"scenari.csv");save(ci,OUT/"intervalli_48.csv")
    decisions=[]
    for m in MARKETS:
        for rule in VARIANTS:
            fit=stats[(stats.market==m)&(stats.method==rule)].set_index("phase")
            bounds=ci[(ci.market==m)&(ci.method==rule)].set_index(["tipo","base"])
            port=econ[(econ.market==m)&(econ.method==rule)].set_index(["bps","lag","phase"])
            base=econ[(econ.market==m)&(econ.method=="U109")].set_index(["bps","lag","phase"])
            z=port.loc[(15,0,"intero")]
            predictive=(fit.loc["intero","brier_gain"]>=.02 and bounds.loc[("brier","BASE"),"high"]<0
                        and (fit.loc[["dal2024","senza2025"],"brier_gain"]>0).all())
            trade=(z.vs_U109>=.02 and z.maxdd>=base.loc[(15,0,"intero"),"maxdd"]-.02 and
                   bounds.loc[("log_mensile","U109"),"low"]>0 and
                   all(port.loc[idx,"vs_U109"]>0 for idx in [(30,0,"intero"),(15,1,"intero"),(15,0,"senza2025"),(15,0,"dal2024")]))
            decisions.append(dict(market=m,method=rule,pass_prediction=predictive,pass_economic=trade))
    save(pd.DataFrame(decisions),OUT/"decisioni.csv")


if __name__=="__main__":
    verify()
