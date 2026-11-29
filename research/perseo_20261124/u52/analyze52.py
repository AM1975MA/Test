"""Audit full replays, start-date robustness and concentration of U52 gains."""

import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from run52 import OUT
from pair52 import EARLY, FREE, INDIVIDUAL, JOINT, LEARNED, PARITY

sys.path.insert(0,str(Path("u48_ranking").resolve()))
from analyze48 import KEY, intervals
from run46 import statistics


STAT=("n","edge","lower","upper","sim_lower","sim_upper","without_top3")
START=pd.Timestamp("2020-01-02")
END=pd.Timestamp("2026-07-01")


def month_returns(nav):
    stop=nav.date.max()
    period=nav.date.where(nav.date<stop,stop-pd.Timedelta(days=1)).dt.to_period("M")
    level=nav.assign(month=period).groupby(KEY+["month"]).nav.last().pipe(np.log)
    return (level-level.groupby(level=KEY).shift(fill_value=0.)).rename("ret").reset_index()


def account_report(month):
    estimates=[]
    important=[]
    years=(END-START).days/365.2425
    for conditions,window in month.groupby(KEY[2:]):
        values=window.pivot(index="month",columns=["market","rule"],values="ret")
        assert len(values)==78
        for control,arms in (("U44",(PARITY,EARLY,*LEARNED)),(PARITY,(EARLY,)),(EARLY,LEARNED)):
            series=values.loc[:,values.columns.get_level_values("rule").isin(arms)]
            reference=values.xs(control,axis=1,level="rule")
            spread=series.sub(reference,axis=1,level="market")
            estimates.extend((*row,*conditions,control) for row in intervals(spread,12.))
            for (market,rule),gain in spread.items():
                best=gain[gain>0.].nlargest(3)
                baseline=reference[market].sum()
                control_cagr=np.expm1(baseline/years)
                for label,omit in (("INTEGRALE",0.), *((str(m),v) for m,v in best.items()), ("TRE_MESI",best.sum())):
                    value=np.expm1((baseline+gain.sum()-omit)/years)
                    important.append((market,rule,*conditions,control,label,omit,value,value-control_cagr))
    pd.DataFrame(estimates,columns=["market","rule",*STAT,*KEY[2:],"comparator"]).to_csv(OUT/"INTERVALLI_CONTO.csv",index=False)
    pd.DataFrame(important,columns=["market","rule",*KEY[2:],"comparator","omitted","removed_edge","cagr","delta_cagr"]).to_csv(
        OUT/"CONCENTRAZIONE.csv",index=False)


def initial_window(nav, choices):
    cut=choices[(choices.bps==15)&choices.u51_window].groupby("market").date.min()
    rows=[]
    for key,g in nav[nav.rule.isin(["U44",PARITY,EARLY])].groupby(KEY,sort=False):
        end=cut.loc[key[0]]
        block=g[g.date<=end]
        assert block.date.iloc[-1]==end
        prefit=(choices.market==key[0])&(choices.bps==key[2])&(choices.date<end)&choices.changed
        changed=int(prefit.sum()) if key[1]==EARLY else 0
        rows.append(dict(zip(KEY,key),**statistics(block.date.to_list(),block.nav.to_numpy()),changes=changed))
    result=pd.DataFrame(rows)
    merged=result.merge(result[result.rule.eq("U44")].drop(columns="rule"),on=["market",*KEY[2:]],suffixes=("","_base"))
    for key in ("cagr","maxdd","ret"):
        merged[f"delta_{key}"]=merged[key]-merged[f"{key}_base"]
    merged.to_csv(OUT/"PRIMA_DI_U51.csv",index=False)


def pair_report(oracle,forecast):
    diagnostics=oracle.groupby("market").agg(dates=("date","size"), alternatives=("choices","sum"),
        fixed_mean=("fixed_a","mean"),free_mean=("free_pair","mean"),a_mean=("a_vs_u44","mean"),
        fixed_with_room=("fixed_a",lambda s:(s>.0025).mean()),free_with_room=("free_pair",lambda s:(s>.0025).mean()))
    diagnostics.to_csv(OUT/"SINTESI_ORACLE.csv")
    p=forecast.assign(month=forecast.date.dt.to_period("M"))
    base=p.groupby(["market","rule"]).agg(dates=("date","size"),accepted=("accepted","sum"),
        best_expected=("expected","max"),ungated_edge=("real_edge","mean"),
        positive_payoff=("real_edge",lambda s:(s>.0025).mean()),failure=("real_edge",lambda s:(s<-.01).mean()))
    base.to_csv(OUT/"SINTESI_PREVISIONI.csv")
    panel=p.pivot(index="month",columns=["market","rule"],values="real_edge")
    shared=panel.dropna()
    rows=[]
    for scope,z in (("TUTTI",panel),("COMUNI",shared)):
        z=z.reindex(pd.period_range(z.index[0],z.index[-1],freq="M"))
        arms=z.loc[:,z.columns.get_level_values("rule").isin([JOINT,FREE])]
        s=arms.sub(z.xs(INDIVIDUAL,axis=1,level="rule"),axis=1,level="market")
        rows.extend((*v,scope) for v in intervals(s,1.))
    pd.DataFrame(rows,columns=["market","rule",*STAT,"scope"]).to_csv(OUT/"INTERVALLI_PREVISIONI.csv",index=False)
    return len(shared)


def main():
    def read(name,**kwargs):
        return pd.read_csv(OUT/f"{name}.csv",float_precision="round_trip",**kwargs)

    choices=read("SCELTE_A",parse_dates=["known","date"])
    arms=read("RAMI",parse_dates=["known","date","maturity"])
    pred=read("PREVISIONI",parse_dates=["known","date","maturity","last_maturity"])
    oracle=read("ORACLE",parse_dates=["date","maturity"])
    assert (choices.known<choices.date).all() and (arms.known<arms.date).all() and (arms.date<arms.maturity).all()
    assert (pred.known<pred.date).all() and (pred.last_maturity<pred.date).all() and pred.months.between(24,48).all()
    assert np.all(pred.accepted.eq((pred.expected>.002)&(pred.p_harm<.4)))
    pairs=pred.merge(arms,on=["market","date","index"],validate="m:1")
    assert len(pairs)==len(pred)
    np.testing.assert_array_equal(pairs.real_edge,pairs.delta_log_nav)
    assert pairs.loc[pairs.rule.ne(FREE),"fixed_a"].all()
    full=read("CONTI").query('period=="INTERO"').set_index(KEY)
    nav=read("NAV",parse_dates=["date"])
    for key,group in nav.groupby(KEY):
        x=group.nav.to_numpy()
        assert x[0]==1. and (x>0).all() and group.date.is_monotonic_increasing and group.date.is_unique
        assert (group.date.iloc[0],group.date.iloc[-1])==(START,END)
        check=statistics(group.date.to_list(),x)
        np.testing.assert_allclose([check["cagr"],check["maxdd"]],full.loc[key,["cagr","maxdd"]].to_numpy(float),rtol=0.,atol=1e-12)
    errors=float(full[["cash_error","unit_error"]].max().max())
    assert errors<1e-9 and len(full)==72
    initial_window(nav,choices)
    monthly=month_returns(nav)
    monthly.to_csv(OUT/"MESI_CONTO.csv",index=False)
    account_report(monthly)
    common=pair_report(oracle,pred)
    summary=dict(status="PASS",accounts=len(full),states=len(oracle),branches=len(arms),forecasts=len(pred),
                 shared_forecast_months=common,parity_with_U51=12,parity_with_U44=6,max_account_error=errors)
    (OUT/"QA_FINALE.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(summary,flush=True)


if __name__=="__main__":
    main()
