"""Statistiche appaiate per piano e intervalli simultanei sui 72 contrasti preregistrati."""
import numpy as np
import pandas as pd
from common import OUT,PREV,KEY,VARS,MARKETS,VARIANTS,load_csv,save
from verifica_code import cover
from analisi_sfida import block_intervals,economic

BASES=["DIREZIONE","CALIBRATO"]
METHODS=["DIREZIONE",*VARIANTS]
NEW=list(VARIANTS)[1:]
TARGETS=["decile","estremi","segno"]

def loss(y,p):
    return y*(1-p)**2+(1-y)*p**2

def logarithmic(y,p):
    p=np.clip(p,1e-15,1-1e-15)
    return -y*np.log(p)-(1-y)*np.log1p(-p)

def assess():
    df=load_csv(OUT/"previsioni_full.csv.gz")
    plans=[];short=[];coverage=[];rankst=[]
    for (m,date),g in df.groupby(["market","date"]):
        g=g.sort_values("ticker").set_index("ticker")
        obs=g.dropna(subset=["upper","lower"])
        coverage.append(dict(market=m,date=date,end=g.end.iloc[0],forecast=len(g),observed=len(obs)))
        if obs.empty: continue
        u=obs.upper.to_numpy();mass=(obs.upper+obs.lower).to_numpy()
        obs_rank=obs.ret.rank(method="average",ascending=False)
        for method in METHODS:
            e=obs[method+"_e"].to_numpy();q=obs[method+"_q"].to_numpy();p=e*q
            for target,brier,ll in [
                ("decile",np.mean(loss(u,p)),np.mean(logarithmic(u,p))),
                ("estremi",np.mean(loss(mass,e)),np.mean(logarithmic(mass,e))),
                ("segno",np.sum(u*(1-q)**2+(mass-u)*q**2)/mass.sum(),
                 -np.sum(u*np.log(q)+(mass-u)*np.log1p(-q))/mass.sum())]:
                plans.append(dict(market=m,date=date,method=method,target=target,brier=brier,logloss=ll))
            pool=g[~g.incumbent]
            names=pool[method+"_p"].sort_values(ascending=False,kind="stable").head(3).index
            complete=len(names)==3 and g.loc[names,"upper"].notna().all()
            t=names[0]
            position=obs_rank.get(t,np.nan)
            short.append(dict(market=m,date=date,method=method,complete=complete,first=t,n=len(obs),
                              covered=cover(obs.upper,names) if complete else np.nan,
                              first_rank=position, first_rank_fraction=position/len(obs),
                              first_upper=g.at[t,"upper"],first_lower=g.at[t,"lower"]))
    save(pd.DataFrame(coverage),OUT/"copertura_esiti.csv")
    d=pd.DataFrame(plans);save(d,OUT/"perdite_per_piano.csv.gz")
    sr=pd.DataFrame(short);save(sr,OUT/"rosa_per_piano.csv.gz")
    # Common candidate-complete dates within each market for the descriptive top-three comparisons.
    paired=sr.groupby(["market","date"]).complete.transform("all")
    save(sr[paired].groupby(["market","method"]).agg(plans=("date","size"),hits=("covered","sum"),
         coverage=("covered","mean"),first_upper=("first_upper","mean"),first_lower=("first_lower","mean"),
         mean_first_rank=("first_rank","mean"),mean_fraction=("first_rank_fraction","mean")).reset_index(),
         OUT/"diagnostica_rosa.csv")
    summaries=[]
    for period,f in [("intero",d),("dal2024",d[d.date.dt.year>=2024]),("senza2025",d[d.date.dt.year!=2025])]:
        v=f.groupby(["market","target","method"]).agg(n=("date","size"),start=("date","min"),end=("date","max"),
             brier=("brier","mean"),logloss=("logloss","mean")).reset_index()
        for base in BASES:
            ref=v[v.method.eq(base)].set_index(["market","target"]).brier
            v["gain_"+base]=1-v.brier/ref.reindex(pd.MultiIndex.from_frame(v[["market","target"]])).to_numpy()
        summaries.append(v.assign(period=period))
    summary=pd.concat(summaries,ignore_index=True);save(summary,OUT/"metriche.csv")
    wide=d.pivot(index=["market","target","date"],columns="method",values="brier")
    groups={}
    for m in MARKETS:
        for t in TARGETS:
            f=wide.loc[(m,t)]
            for method in NEW:
                for base in BASES:
                    groups[m,t,method,base]=(f[method]-f[base]).rename("delta").reset_index()
    ci=block_intervals(groups,["market","target","method","base"])
    assert len(ci)==72
    save(ci,OUT/"intervalli_72.csv")
    decision=summary[summary.method.isin(NEW)].pivot(index=["market","target","method"],columns="period",values="gain_CALIBRATO")
    sig=ci.pivot(index=["market","target","method"],columns="base",values="high").reindex(decision.index)
    decision["favorisce_entrambi_95"]=(sig<0).all(axis=1)
    for base in BASES:
        against=summary[summary.method.isin(NEW)].pivot(index=["market","target","method"],columns="period",values="gain_"+base)
        decision["stabile_"+base]=against[["dal2024","senza2025"]].gt(0).all(axis=1)
    decision["supera"]=(decision.intero>=.02)&decision.favorisce_entrambi_95&decision.stabile_CALIBRATO&decision.stabile_DIREZIONE
    save(decision.reset_index(),OUT/"decisioni.csv")
    for m in MARKETS:
        v=load_csv(OUT/f"variabili_{m}_full.csv.gz")
        for date,h in v.groupby("date"):
            have=h[["kurt_raw","kurt_trim_raw"]].notna().all(axis=1)
            raw=h.loc[have,"kurt_raw"].rank(pct=True)
            trim=h.loc[have,"kurt_trim_raw"].rank(pct=True)
            rankst.append(dict(market=m,date=date,n=len(h),n_valid=len(raw),
                         spearman=raw.corr(trim),mean_rank_change=(raw-trim).abs().mean(),
                         max_rank_change=(raw-trim).abs().max(),
                         **{c+"_valid":h[c+"_raw"].notna().sum() for c in VARS}))
    rankst=pd.DataFrame(rankst);save(rankst,OUT/"stabilita_curtosi.csv")
    print("Confronti",len(ci),"target/mercato/variante promossi",int(decision.supera.sum()),flush=True)

if __name__=="__main__":
    import sys
    if "conti" in sys.argv: economic(OUT,"momenti",("DIREZIONE","COMBINATO"))
    else: assess()
