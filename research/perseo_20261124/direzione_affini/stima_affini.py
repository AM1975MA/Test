"""Direzione condizionata al rischio archiviato. Controllo proprio e placebo appaiato."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import argparse
import numpy as np
import pandas as pd
from scipy.special import expit,logit
from affini import OUT,INPUT,PROJECT,KEY,CUT,OWN,PEER,load_csv,save
from estrai import BASE,PARENT
from modelli_momenti import fit_offset, weights
from conferma import run as replay
from conto import verify_native

RULES = ("LOCALE","AFFINI")
SHAM = ["placebo_"+k for k in PEER]


def data_for(span):
    raw = load_csv(INPUT/f"variabili_{span}.csv.gz")
    with ZipFile(PROJECT/"previsione_sfida/probabilita_decili.zip") as z, z.open("previsioni_decili_full.csv.gz") as f:
        extra = pd.read_csv(f,compression="gzip",usecols=KEY+["conditional","lower","dir_lower"],parse_dates=["date"])
    news = load_csv(OUT/f"variabili_{span}.csv.gz")
    d = raw.merge(extra,on=KEY,validate="one_to_one").merge(news[KEY+OWN+PEER],on=KEY,validate="one_to_one")
    assert len(d)==len(raw)==len(news)
    d.loc[d.upper.isna(),"lower"] = np.nan
    d["mass"] = d.upper+d.lower
    d["e"] = d.dir_upper+d.dir_lower
    assert (d.e.between(0,1) & d.conditional.between(0,1)).all()
    d = d.sort_values(KEY).reset_index(drop=True)
    grouping = d.groupby(["market","date"])
    # Greatest e first with lexical tie-break, then map to decile (10 = highest).
    descending = grouping.e.rank(method="first",ascending=False)
    n = grouping.e.transform("size")
    d["risk_decile"] = np.ceil((n+1-descending)*10/n).astype(int)
    d["quintile"] = (d.risk_decile+1)//2
    d[SHAM] = 0.
    for (m,date,q),g in d.groupby(["market","date","quintile"]):
        seed = int.from_bytes(sha256(f"Perseo-20261207:{m}:{date:%Y%m%d}:{q}".encode()).digest()[:8],"big")
        shuffle = np.random.default_rng(seed).permutation(len(g))
        d.loc[g.index,SHAM] = g[PEER].to_numpy()[shuffle]
    return d


def fit(span):
    d = data_for(span)
    d["month"] = d.date.dt.to_period("M")
    mk = ["int_"+m for m in ["USA","EU","TR"]]
    for k in mk:
        d[k] = d.market.eq(k[4:]).astype(float)
    cols = mk+BASE+OWN
    local = d[cols].to_numpy()
    offset = logit(np.clip(d.conditional.to_numpy(),1e-6,1-1e-6))
    result, coefs = [], []
    for month,g in d.groupby("month"):
        tr = d[d.end.lt(month.start_time)&d.mass.gt(0)]
        if tr.month.nunique()<12:
            continue
        ii,jj = tr.index,g.index
        w = weights(tr,tr.mass.to_numpy())
        target = (tr.upper/tr.mass).to_numpy()
        assert np.isclose(w.sum(),tr.month.nunique())
        b = fit_offset(local[ii],target,w,offset[ii])
        train_logit = offset[ii]+local[ii]@b
        test_logit = offset[jj]+local[jj]@b
        row = g[KEY+["known","end","upper","lower","forward_return","e","risk_decile"]].copy()
        row["LOCALE"] = expit(test_logit)
        label = dict(month=str(month),n=len(tr),last_label=tr.end.max())
        coefs.append(dict(**label,method="LOCALE",**dict(zip(cols,b))))
        for method,features in [("AFFINI",PEER),("PLACEBO",SHAM)]:
            coef = fit_offset(tr[features].to_numpy(),target,w,train_logit)
            row[method] = expit(test_logit+g[features].to_numpy()@coef)
            coefs.append(dict(**label,method=method,**dict(zip(features,coef))))
        result.append(row)
    result = pd.concat(result,ignore_index=True).sort_values(KEY).reset_index(drop=True)
    save(result,OUT/f"previsioni_{span}.csv.gz")
    save(pd.DataFrame(coefs),OUT/f"coefficienti_{span}.csv")
    return result


def builder(name,span,base,out):
    d = load_csv(out/f"previsioni_{span}.csv.gz")
    est = d[d.market.eq(name)].set_index(["date","ticker"])
    combos = load_csv(PARENT/f"scelte_{name}_{span}.csv.gz").query("rule=='COMBINATO'")
    pairs = combos[["date","known","old","chosen"]].drop_duplicates().sort_values("date")
    assert pairs.date.is_unique
    plans = {rule:base.plans.copy() for rule in ["U109",*RULES]}
    signals, ends = [], []
    for r in pairs.itertuples():
        slot = "a" if base.plans.at[r.date,"a"]==r.old else "b"
        assert base.plans.at[r.date,slot]==r.old and r.known<r.date
        choice = dict.fromkeys(RULES,r.old)
        a,b = (r.date,r.chosen),(r.date,r.old)
        available = a in est.index and b in est.index
        details = {}
        if available:
            cand,old = est.loc[a],est.loc[b]
            for field in ["e","risk_decile",*RULES]:
                details["c_"+field],details["t_"+field] = cand[field],old[field]
            if r.chosen!=r.old:
                for rule in RULES:
                    if cand[rule]>.5 and cand[rule]>old[rule] and cand.e*cand[rule]>old.e*old[rule]:
                        choice[rule] = r.chosen
                        plans[rule].at[r.date,slot] = r.chosen
        signals.append(dict(origin=r.date,date=r.date,known=r.known,old=r.old,proposta=r.chosen,available=available,**choice,**details))
        j = base.plans.index.get_loc(r.date)+1
        if j<len(base.plans):
            ends.append(dict(origin=r.date,end=base.plans.index[j]))
    return plans,pd.DataFrame(signals),pd.DataFrame(ends)


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("task",choices=["stima","USA","EU","TR"])
    cli.add_argument("inputs",nargs="?",type=Path)
    opt = cli.parse_args()
    if opt.task=="stima":
        full,prefix = fit("full"),fit("prefix")
        cols = KEY+["known","e","risk_decile",*RULES,"PLACEBO"]
        pd.testing.assert_frame_equal(full.loc[full.date<=CUT,cols].reset_index(drop=True),prefix[cols],atol=1e-12,rtol=1e-12)
        print("Previsioni full e prefix",len(full),len(prefix))
    else:
        replay(opt.task,opt.inputs,OUT,builder,"affini")
        verify_native(opt.task,OUT,"affini")
