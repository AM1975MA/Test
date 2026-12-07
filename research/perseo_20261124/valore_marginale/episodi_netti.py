"""Generate pre-order features and isolated, net account outcomes for the archived proposals."""
import argparse
import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import logit

HERE = Path(__file__).resolve().parent
PROJECT = Path(os.environ.get("PERSEO_PROJECT", HERE.parent))
sys.path.insert(0,str(PROJECT/"spettro_momenti"))
from common import load_csv, WORK, save, state
from episodi import market, build_tapes, simulate, TRADE

OUT = HERE/"risultati"
OUT.mkdir(exist_ok=True)
PARENT = PROJECT/"spettro_momenti"/"risultati"
FEATURES = ["q_gap","p_logodds_gap","accordo","downside_ratio"]


def predictions_inputs(name,span,base):
    src=load_csv(PARENT/f"scelte_{name}_{span}.csv.gz")
    with np.load(WORK/"corrette"/f"{name}.npz") as f:
        dates=pd.DatetimeIndex(f["dates"])
        n=dates.searchsorted(base.days[-1],side="right")
        dates,close,names=dates[:n],f["close"][:n],pd.Index(f["names"])
    rows=[]
    for date,g in src.groupby("date"):
        s=g[g.rule=="COMBINATO"]
        old,new,known=s.iloc[0][["old","chosen","known"]]
        if old==new: continue
        r=s[s.ticker==new].iloc[0]
        assert r.eligible and r.reserve_ok and known<date
        di=g.loc[g.rule=="DIREZIONE","chosen"].unique()
        assert len(di)==1
        i=dates.get_loc(known)
        ids=names.get_indexer([new,old])
        assert min(ids)>=0
        px=close[max(i-63,0):i+1,ids]
        ret=px[1:]/px[:-1]-1
        good=np.isfinite(ret).all(axis=1)
        downside=np.nan
        if good.sum()>=50:
            dev=np.maximum(np.sqrt((np.minimum(ret[good],0.)**2).mean(axis=0)),1e-4)
            downside=np.log(dev[0]/dev[1])
        lp=logit(np.clip([r.p,r.p_old],1e-6,1-1e-6))
        rows.append(dict(market=name,date=date,known=known,old=old,new=new,q_gap=r.q-r.q_old,
                         p_logodds_gap=lp[0]-lp[1],accordo=int(di[0]==new),downside_ratio=downside))
    return pd.DataFrame(rows)


def labels(name,span,inputs):
    base=state(name,span)
    raw=predictions_inputs(name,span,base)
    cache=WORK/"corrette"
    us=market.macro(inputs,cache)
    mod,engine=market.load_reentry(inputs)
    native=load_csv(PARENT/f"nav_momenti_{name}.csv.gz").query("method=='U109' and lag==0 and bps==15").set_index("date").nav
    native_orders=load_csv(PARENT/f"ordini_momenti_{name}.csv.gz").query("method=='U109' and lag==0 and bps==15")
    rows=[]
    checkpoint=OUT/f"episodi_{name}_{span}.csv"
    for r in raw.itertuples(index=False):
        result=dict(r._asdict(),restore=pd.NaT,end=pd.NaT,y=np.nan,initial=np.nan,keep=np.nan,change=np.nan,prefix_error=np.nan)
        j=base.plans.index.get_loc(r.date)+1
        if j<len(base.plans):
            restore=base.plans.index[j]
            i=base.days.get_loc(restore)+1
            if i<len(base.days):
                end=base.days[i]
                plan=base.plans.loc[:end].copy()
                slot="a" if plan.at[r.date,"a"]==r.old else "b"
                assert plan.at[r.date,slot]==r.old
                plan.at[r.date,slot]=r.new
                m=market.prepare(name,cache,us.loc[:end],end=end,plans=plan)
                assert m.reserve.target.eq(1).all() and m.reserve.target_benchmark.eq(0).all()
                tape=build_tapes(m)[0]["CONTROLLO"]
                nav,orders,audit=simulate(m,tape,"CONTROLLO",15,0,0,mod,engine)
                err=float((nav.loc[:r.date]-native.reindex(nav.loc[:r.date].index)).abs().max())
                assert err<2e-6 and audit["max_nav_error"]<2e-6
                pd.testing.assert_frame_equal(orders.loc[orders.date<r.date,TRADE].reset_index(drop=True),
                     native_orders.loc[native_orders.date<r.date,TRADE].reset_index(drop=True),atol=2e-6,rtol=1e-10)
                result.update(restore=restore,end=end,y=np.log(nav.at[end]/native.at[end]),
                              initial=nav.at[r.date],keep=native.at[end],change=nav.at[end],prefix_error=err)
        rows.append(result)
        if len(rows)%10==0 or len(rows)==len(raw):
            tmp=checkpoint.with_suffix(".tmp")
            save(pd.DataFrame(rows),tmp)
            tmp.replace(checkpoint)
            print(name,span,len(rows),"/",len(raw),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("market")
    p.add_argument("span",choices=["full","prefix"])
    p.add_argument("inputs",type=Path)
    a=p.parse_args()
    labels(a.market,a.span,a.inputs)
