"""Independent conditional allocation and paired diversification controls."""

import numpy as np
import pandas as pd

from forecast import build, order, utility
from portfolio import Rule, execute, plans
from run46 import CASES, GEO, OUT, STUDY, by_period, load_prices, solve_budget
from universe import prepare


def choices(frame,pred):
    score = frame.trend[:,2] if pred is None else utility(pred.individual)
    return order(frame,score)


def paired_plan(universe,pred,start,datetimes,seed=None):
    pending = {}
    for f in universe.frames:
        if not start<=f.day<len(datetimes)-1:
            continue
        rank = choices(f,pred.get(f.day))
        top,tail = rank[:2],rank[2:12]
        if seed is not None:
            rng = np.random.default_rng(np.random.SeedSequence((seed,int(datetimes[f.day].strftime("%Y%m")))))
            top = np.r_[top,rng.choice(tail,size=2,replace=False)]
        elif f.cluster[top[0]]==f.cluster[top[1]]:
            add = tail[f.cluster[tail]!=f.cluster[top[0]]]
            if len(add)>=2:
                top = np.r_[top,add[:2]]
        pending[f.day] = f.asset[top],f.cluster[top],1.
    return pending


def main():
    lines = []
    base = pd.read_csv(OUT/"SINTESI.csv")
    for market in GEO:
        prices,_ = load_prices(market)
        start = prices.dates.get_loc(STUDY)
        universe = prepare(prices)
        pred,*_ = build(prices,universe)
        four = Rule("IND",4,True)
        cap,_ = plans(prices,universe,pred,four,start)
        cond = paired_plan(universe,pred,start,prices.dates)
        controls = [(f"4_CASUALE_{seed}",paired_plan(universe,pred,start,prices.dates,seed),Rule("IND",4),CASES[:1])
                    for seed in range(12)]
        arms = [("PRED_4_VETO",cap,four,CASES),("PRED_2_O_4_CLUSTER",cond,Rule("IND",4),CASES)]
        for name,plan,rule,cases in (*arms,*controls):
            for bps,lag in cases:
                nav,exp,positions,clusters,_,_ = execute(prices,universe,plan,start,rule,bps,lag,solve_budget)
                base_slice = base.query('market==@market and bps==@bps and lag==@lag').set_index(["rule","period"])
                for row in by_period(prices.dates[start:],nav):
                    a = base_slice.loc["PRED_2",row["period"]]
                    b = base_slice.loc["PRED_4",row["period"]]
                    lines.append(dict(market=market,rule=name,bps=bps,lag=lag,**row,
                        four_dates=sum(len(p[0])==4 for p in plan.values()),positions=positions.mean(),
                        exposure=exp.mean(),max_cluster_mean=clusters.mean(),
                        cagr_vs_two=row["cagr"]-a.cagr,dd_vs_two=row["maxdd"]-a.maxdd,
                        cagr_vs_four=row["cagr"]-b.cagr,dd_vs_four=row["maxdd"]-b.maxdd))
        print(market,"controlli di allocazione completati",flush=True)
    pd.DataFrame(lines).to_csv(OUT/"APPROFONDIMENTO_ALLOCAZIONE.csv",index=False)


if __name__=="__main__":
    main()
