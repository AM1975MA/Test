"""Audit each rare historical MEDIA decision through the full native account path."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from episodi_netti import OUT, PARENT, WORK, load_csv, save, state
from episodi import market, build_tapes, simulate


def audit(name,inputs):
    data=load_csv(OUT/"previsioni_full.csv")
    data=data[data.market.eq(name)&data.buy_MEDIA]
    base=state(name,"full")
    native=load_csv(PARENT/f"nav_momenti_{name}.csv.gz").query("method=='U109' and lag==0 and bps==15").set_index("date").nav
    all_nav=load_csv(OUT/f"nav_valore_{name}.csv.gz").query("method=='MEDIA' and lag==0 and bps==15").set_index("date").nav
    cache=WORK/"corrette"
    us=market.macro(inputs,cache)
    mod,engine=market.load_reentry(inputs)
    rows=[]
    for r in data.itertuples():
        plan=base.plans.copy()
        slot="a" if plan.at[r.date,"a"]==r.old else "b"
        assert plan.at[r.date,slot]==r.old
        plan.at[r.date,slot]=r.new
        acct=market.prepare(name,cache,us,end=base.days[-1],plans=plan)
        assert acct.reserve.target.eq(1).all() and acct.reserve.target_benchmark.eq(0).all()
        nav,orders,audit=simulate(acct,build_tapes(acct)[0]["CONTROLLO"],"CONTROLLO",15,0,0,mod,engine)
        assert audit["max_nav_error"]<2e-6
        diff=np.log(nav/native)
        i=diff.index.get_loc(r.end)
        assert abs(diff.at[r.end]-r.y)<2e-9 and diff.loc[:r.date].abs().max()<1e-8
        rows.append(dict(market=name,date=r.date,new=r.new,old=r.old,end=r.end,y=r.y,
                         plus5=diff.iloc[min(i+5,len(diff)-1)],plus21=diff.iloc[min(i+21,len(diff)-1)],
                         plus63=diff.iloc[min(i+63,len(diff)-1)],terminale=diff.iloc[-1],
                         politica_completa_terminale=np.log(all_nav.iloc[-1]/native.iloc[-1])))
    save(pd.DataFrame(rows),OUT/f"diagnosi_media_{name}.csv")


if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("market")
    a.add_argument("inputs",type=Path)
    opt=a.parse_args()
    audit(opt.market,opt.inputs)
