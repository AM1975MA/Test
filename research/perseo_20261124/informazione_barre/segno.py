"""Verifica esplorativa registrata dopo la diagnosi: probabilità delle due code a rischio congelato."""
import argparse
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
from scipy.special import logit,expit
from estrai import OUT,PROJECT,PARENT,KEY,BASE,NEW,load_csv,save,CUT
from modelli_momenti import fit_offset,weights
from conferma import run as replay
from conto import verify_native

RULES=("QBASE","QNUOVE")


def fit(span):
    f=load_csv(OUT/f"variabili_{span}.csv.gz")
    with ZipFile(PROJECT/"previsione_sfida/probabilita_decili.zip") as z,z.open("previsioni_decili_full.csv.gz") as a:
        archive=pd.read_csv(a,compression="gzip",usecols=KEY+["dir_lower","lower","conditional"],parse_dates=["date"])
    d=f.merge(archive,on=KEY,validate="one_to_one")
    d.loc[d.upper.isna(),"lower"]=np.nan
    d["mass"]=d.upper+d.lower
    d["e"]=d.dir_upper+d.dir_lower
    for m in ["USA","EU","TR"]: d["int_"+m]=d.market.eq(m).astype(float)
    cal=["int_USA","int_EU","int_TR",*BASE]
    offset=logit(np.clip(d.conditional.to_numpy(),1e-6,1-1e-6))
    d["month"]=d.date.dt.to_period("M")
    predictions=[];coeff=[]
    for mo,g in d.groupby("month"):
        tr=d[d.end.lt(mo.start_time)&d.mass.gt(0)]
        if tr.month.nunique()<12:continue
        row=g[KEY+["end","upper","lower","e"]].copy()
        w=weights(tr,tr.mass.to_numpy())
        assert np.isclose(w.sum(),tr.month.nunique())
        for rule,cols in [("QBASE",cal),("QNUOVE",cal+NEW)]:
            coef=fit_offset(tr[cols].to_numpy(),(tr.upper/tr.mass).to_numpy(),w,offset[tr.index])
            row[rule]=expit(offset[g.index]+g[cols].to_numpy()@coef)
            coeff.append(dict(month=str(mo),method=rule,n=len(tr),last_label=tr.end.max(),**dict(zip(cols,coef))))
        predictions.append(row)
    result=pd.concat(predictions,ignore_index=True).sort_values(KEY).reset_index(drop=True)
    save(result,OUT/f"segno_{span}.csv.gz")
    save(pd.DataFrame(coeff),OUT/f"coefficienti_segno_{span}.csv")
    return result


def builder(name,span,base,out):
    predictions=load_csv(out/f"segno_{span}.csv.gz")
    est=predictions[predictions.market.eq(name)].set_index(["date","ticker"])
    pairs=load_csv(PARENT/f"scelte_{name}_{span}.csv.gz").query("rule=='COMBINATO'")
    pairs=pairs[["date","known","old","chosen"]].drop_duplicates().sort_values("date")
    assert pairs.date.is_unique
    plans={rule:base.plans.copy() for rule in ["U109",*RULES]}
    signals=[];ends=[]
    for r in pairs.itertuples():
        slot="a" if base.plans.at[r.date,"a"]==r.old else "b"
        assert base.plans.at[r.date,slot]==r.old and r.known<r.date
        choice=dict.fromkeys(RULES,r.old)
        a,b=(r.date,r.chosen),(r.date,r.old)
        available=a in est.index and b in est.index
        if r.chosen!=r.old and available:
            cand,old=est.loc[a],est.loc[b]
            for rule in RULES:
                if cand[rule]>.5 and cand[rule]>old[rule] and cand.e*cand[rule]>old.e*old[rule]:
                    choice[rule]=r.chosen
                    plans[rule].at[r.date,slot]=r.chosen
        signals.append(dict(origin=r.date,date=r.date,known=r.known,old=r.old,proposta=r.chosen,available=available,**choice))
        j=base.plans.index.get_loc(r.date)+1
        if j<len(base.plans):ends.append(dict(origin=r.date,end=base.plans.index[j]))
    return plans,pd.DataFrame(signals),pd.DataFrame(ends)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("task",choices=["stima","USA","EU","TR"])
    p.add_argument("inputs",type=Path,nargs="?")
    opt=p.parse_args()
    if opt.task=="stima":
        full=fit("full");prefix=fit("prefix")
        cols=KEY+["e",*RULES]
        pd.testing.assert_frame_equal(full.loc[full.date<=CUT,cols].reset_index(drop=True),prefix[cols],atol=1e-12,rtol=1e-12)
    else:
        replay(opt.task,opt.inputs,OUT,builder,"segno")
        verify_native(opt.task,OUT,"segno")
