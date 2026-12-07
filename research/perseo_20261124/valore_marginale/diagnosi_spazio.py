"""Non-investable diagnostic: replays decisions with revealed, isolated episode outcomes."""
import argparse
from pathlib import Path
import numpy as np
from episodi_netti import OUT, PARENT, WORK, load_csv, save, state
from episodi import market, build_tapes, simulate, metrics, rotations
import pandas as pd


def analyse(name,inputs):
    data=load_csv(OUT/"previsioni_full.csv")
    data=data[data.market.eq(name)&data.formed&data.y.notna()]
    base=state(name,"full")
    clock=rotations("selezione_regionale.csv",name).index
    plan=base.plans.copy()
    for r in data[data.y>0].itertuples():
        slot="a" if plan.at[r.date,"a"]==r.old else "b"
        assert plan.at[r.date,slot]==r.old
        plan.at[r.date,slot]=r.new
    cache=WORK/"corrette"
    us=market.macro(inputs,cache)
    mod,engine=market.load_reentry(inputs)
    acct=market.prepare(name,cache,us,end=base.days[-1],plans=plan)
    assert acct.reserve.target.eq(1).all() and acct.reserve.target_benchmark.eq(0).all()
    tape=build_tapes(acct)[0]["CONTROLLO"]
    nav,orders,audit=simulate(acct,tape,"CONTROLLO",15,0,0,mod,engine)
    assert audit["max_nav_error"]<2e-6
    row=dict(market=name,opportunities=len(data),positive=int((data.y>0).sum()),
             stima_hits=int((data.buy_STIMA&(data.y>0)).sum()),
             stima_false=int((data.buy_STIMA&(data.y<=0)).sum()),
             **metrics(nav,orders,clock))
    save(pd.DataFrame([row]),OUT/f"diagnosi_spazio_{name}.csv")


if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("market")
    a.add_argument("inputs",type=Path)
    opt=a.parse_args()
    analyse(opt.market,opt.inputs)
