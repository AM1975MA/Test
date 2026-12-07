"""Full native replay of the three frozen decision policies and the U109 control."""
import argparse
from pathlib import Path
import pandas as pd
from episodi_netti import OUT, load_csv
from stima import RULES
from conferma import run
from conto import verify_native


def builder(name,span,base,out):
    frame=load_csv(out/f"previsioni_{span}.csv")
    frame=frame[frame.market==name]
    plans={rule:base.plans.copy() for rule in ("U109","SEMPRE_MATURO",*RULES)}
    signal=[];diag=[]
    for r in frame.itertuples():
        slot="a" if base.plans.at[r.date,"a"]==r.old else "b"
        assert base.plans.at[r.date,slot]==r.old and r.known<r.date
        mature=r.new if r.formed else r.old
        plans["SEMPRE_MATURO"].at[r.date,slot]=mature
        choice={"SEMPRE_MATURO":mature}
        for rule in RULES:
            ticker=r.new if getattr(r,"buy_"+rule) else r.old
            plans[rule].at[r.date,slot]=ticker
            choice[rule]=ticker
        signal.append(dict(origin=r.date,date=r.date,known=r.known,old=r.old,new=r.new,**choice))
        if pd.notna(r.end): diag.append(dict(origin=r.date,end=r.end))
    return plans,pd.DataFrame(signal),pd.DataFrame(diag)


if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("market")
    a.add_argument("inputs",type=Path)
    opt=a.parse_args()
    run(opt.market,opt.inputs,OUT,builder,"valore")
    verify_native(opt.market,OUT,"valore")
