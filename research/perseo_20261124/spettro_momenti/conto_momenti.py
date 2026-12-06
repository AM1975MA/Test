"""Confronto fra le due politiche sulla stessa rosa causale con il replay nativo."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from common import OUT,KEY,MARKETS,load_csv,save
from conto import veto,verify_native
from conferma import run
from episodi import archived

RULES=["DIREZIONE","COMBINATO"]

def builder(name,span,base,out):
    d=load_csv(out/f"previsioni_{span}.csv.gz")
    d=d[d.market.eq(name)]
    choices=[]
    for date,g in d.groupby("date"):
        challengers=g[~g.incumbent].sort_values(["DIREZIONE_p","ticker"],ascending=[False,True]).head(3).copy()
        challengers["rank"]=np.arange(1,len(challengers)+1)
        choices.append(challengers)
    shortlist=pd.concat(choices)
    eligible=veto(name,shortlist,base)
    plans={r:base.plans.copy() for r in ["U109",*RULES]}
    signals=[]; details=[]; diag=[]
    for date,group in shortlist.groupby("date"):
        g=d[d.date.eq(date)]; old=g.old.iloc[0]; oldrow=g[g.incumbent]
        assert len(oldrow)<=1 and (oldrow.empty or oldrow.ticker.iloc[0]==old)
        slot="a" if base.plans.at[date,"a"]==old else "b"
        assert base.plans.at[date,slot]==old
        row=dict(origin=date,date=date,known=g.known.iloc[0],old=old)
        valid=group.copy()
        valid["reserve_ok"]=[eligible[date,t] for t in valid.ticker]
        for rule in RULES:
            p=rule+"_p"; q=rule+"_q"
            qualifies=np.zeros(len(group),dtype=bool)
            if len(oldrow):
                qualifies=(valid.reserve_ok&(valid[q]>.5)&(valid[q]>oldrow[q].iloc[0])&
                           (valid[p]>oldrow[p].iloc[0])).to_numpy()
            ok=valid[qualifies].sort_values([q,"ticker"],ascending=[False,True])
            selected=old if ok.empty else ok.ticker.iloc[0]
            plans[rule].at[date,slot]=selected
            row[rule]=selected
            audit=valid[["date","known","market","ticker","old","rank","reserve_ok",q,p]].copy()
            audit["rule"]=rule; audit["eligible"]=qualifies;audit["chosen"]=selected
            audit["q_old"]=oldrow[q].iloc[0] if len(oldrow) else np.nan
            audit["p_old"]=oldrow[p].iloc[0] if len(oldrow) else np.nan
            details.append(audit.rename(columns={q:"q",p:"p"}))
        signals.append(row)
        if g.end.notna().any():diag.append(dict(origin=date,end=g.end.iloc[0]))
    save(pd.concat(details,ignore_index=True),out/f"scelte_{name}_{span}.csv.gz")
    return plans,pd.DataFrame(signals),pd.DataFrame(diag)

if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("market",choices=MARKETS);a.add_argument("inputs",type=Path)
    p=a.parse_args();run(p.market,p.inputs,OUT,builder,"momenti")
    verify_native(p.market,OUT,"momenti")
    nav=load_csv(OUT/f"nav_momenti_{p.market}.csv.gz")
    print(p.market,"replay completo",len(nav),flush=True)
