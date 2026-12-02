"""Recompute account metrics and paired intervals from the archived daily paths."""
from pathlib import Path
import numpy as np
import pandas as pd

OUT=Path(__file__).resolve().parent/"results"
KEY=["parent","market","bps","policy"]


def run():
    nav=pd.read_csv(OUT/"NAV.csv.gz",parse_dates=["date"])
    orders=pd.read_csv(OUT/"ORDINI.csv.gz",parse_dates=["date"])
    stats=pd.read_csv(OUT/"SINTESI.csv").set_index(KEY+["window"]).sort_index()
    audit=pd.read_csv(OUT/"AUDIT.csv").set_index(KEY)
    assert audit.prefix_nav_error.max()<.001
    fees=orders.bps/10000*orders.notional.abs()+np.where(orders.parent=="U75",orders.bps/15*2,1.)
    np.testing.assert_allclose(fees,orders.cost,rtol=1e-10)
    event=pd.read_csv(OUT/"EPISODI.csv",parse_dates=["exit","entry_or_end"])
    rows=[];monthly=[]
    for key,group in nav.groupby(KEY):
        parent,market,bps,policy=key
        s=group.set_index("date").nav.sort_index()
        assert s.index.is_unique and s.gt(0).all()
        for window,start in [("intero","2020"),("attivo","2022"),("2024+","2024"),("lug26+","2026-07-01")]:
            x=s.loc[start:]
            growth=x.iat[-1]/x.iat[0]
            vals=[growth**(365.25/(x.index[-1]-x.index[0]).days)-1,(x/x.cummax()-1).min(),growth-1]
            np.testing.assert_allclose(vals,stats.loc[(*key,window),["cagr","maxdd","total"]].to_numpy(dtype=float),atol=2e-8)
        if bps!=15:
            continue
        x=s.loc["2022":]
        first=x.groupby(x.index.to_period("M")).first()
        r=np.log(first).diff().dropna()
        for month,value in r.items():
            monthly.append((month,parent,market,policy,value))
        if policy=="base":
            continue
        e=event[(event.parent==parent)&(event.market==market)&(event.bps==bps)&(event.policy==policy)]
        closed=e[e.closed]
        early=closed[(closed.sessions<10)&closed.early_vs_day10_log_return.notna()]
        rows.append((parent,market,policy,len(e),len(closed),int((closed.parent_log_return<np.log1p(-.0038)).sum()),
                     len(early),int((early.early_vs_day10_log_return>0).sum()),
                     early.early_vs_day10_log_return.mean(),closed.sessions.mean()))
    counts=orders.groupby(KEY).size().reindex(audit.index,fill_value=0)
    np.testing.assert_array_equal(counts,audit.orders_full)
    pd.DataFrame(rows,columns="parent market policy episodes closed profitable_approx early wins_early mean_early_log mean_sessions".split()).to_csv(OUT/"ESITI_EPISODI.csv",index=False,float_format="%.12g")
    df=pd.DataFrame(monthly,columns=["period","parent","market","policy","r"])
    p=df.pivot(index="period",columns=["parent","market","policy"],values="r")
    assert p.notna().all().all() and len(p)==58
    rng=np.random.default_rng(8612); n=len(p); length=6
    draws=((rng.integers(0,n,(10000,int(np.ceil(n/length))))[:,:,None]+np.arange(length))%n).reshape(10000,-1)[:,:n]
    values=p.to_numpy()
    # Annualized from 58 complete monthly intervals; last partial month excluded.
    observed=np.expm1(values.mean(axis=0)*12)
    out=[]
    for parent in ["U75","U83"]:
        for market in ["USA","EU","TR"]:
            base=p.columns.get_loc((parent,market,"base"))
            growth_base=np.expm1(values[:,base][draws].mean(axis=1)*12)
            for mode in ["forest","ridge","timer","lag2","foreign"]:
                col=p.columns.get_loc((parent,market,mode))
                difference=np.expm1(values[:,col][draws].mean(axis=1)*12)-growth_base
                out.append((parent,market,mode,n,observed[col]-observed[base],
                            *np.quantile(difference,[.025,.975])))
    pd.DataFrame(out,columns="parent market policy complete_months delta_cagr low95 high95".split()).to_csv(
        OUT/"INTERVALLI.csv",index=False,float_format="%.12g")
    f=pd.read_csv(OUT/"FIT.csv",parse_dates=["refit","latest_maturity"])
    assert (f.latest_maturity<f.refit).all()
    preds=pd.read_csv(OUT/"PREVISIONI.csv.gz",parse_dates=["date","maturity"])
    for model in ["forest","ridge","foreign"]:
        assert preds.loc[preds.date<"2022",model+"_exit"].isna().all()


if __name__=="__main__":
    run()
