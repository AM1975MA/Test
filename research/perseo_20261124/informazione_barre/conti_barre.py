import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import logit
from estrai import OUT, PARENT, MODELS, load_csv
from conferma import run
from conto import verify_native


def builder(name,span,base,out):
    predictions=load_csv(out/f"previsioni_{span}.csv.gz")
    estimates=predictions[predictions.market.eq(name)].set_index(["date","ticker"])
    pairs=load_csv(PARENT/f"scelte_{name}_{span}.csv.gz").query("rule=='COMBINATO'")
    pairs=pairs[["date","known","old","chosen"]].drop_duplicates().sort_values("date")
    assert pairs.date.is_unique
    plans={rule:base.plans.copy() for rule in ["U109",*MODELS]}
    signals=[];ends=[]
    for row in pairs.itertuples():
        slot="a" if base.plans.at[row.date,"a"]==row.old else "b"
        assert base.plans.at[row.date,slot]==row.old and row.known<row.date
        choice=dict.fromkeys(MODELS,row.old)
        a,b=(row.date,row.chosen),(row.date,row.old)
        available=a in estimates.index and b in estimates.index
        if row.old!=row.chosen and available:
            cand,old=estimates.loc[a],estimates.loc[b]
            gaps=logit(cand[list(MODELS)].astype(float))-logit(old[list(MODELS)].astype(float))
            for rule in MODELS:
                if gaps[rule]>0 and (rule=="BASE" or gaps[rule]>gaps["BASE"]):
                    choice[rule]=row.chosen
                    plans[rule].at[row.date,slot]=row.chosen
        signals.append(dict(origin=row.date,date=row.date,known=row.known,old=row.old,proposta=row.chosen,
                            available=available,**choice))
        j=base.plans.index.get_loc(row.date)+1
        if j<len(base.plans): ends.append(dict(origin=row.date,end=base.plans.index[j]))
    return plans,pd.DataFrame(signals),pd.DataFrame(ends)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("market")
    p.add_argument("inputs",type=Path)
    opt=p.parse_args()
    run(opt.market,opt.inputs,OUT,builder,"barre")
    verify_native(opt.market,OUT,"barre")
