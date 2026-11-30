"""Paired forward contrasts. The resampling unit is the calendar month or the dated shock."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def describe(x):
    x=x.dropna()
    return dict(n=len(x), mean=x.mean(), median=x.median(), wins=(np.sign(x)+1).mean()/2,
                omit3=x.sort_values().iloc[:-3].mean() if len(x)>3 else np.nan)


def interval(panel,block,seed):
    x=panel.to_numpy()
    n=len(x)
    if n<2*block:
        return []
    rng=np.random.default_rng(seed)
    start=rng.integers(0,n,(8000,(n+block-1)//block))
    ix=((start[:,:,None]+np.arange(block))%n).reshape(len(start),-1)[:,:n]
    mu=np.nanmean(x,axis=0)
    draws=np.nanmean(x[ix],axis=1)
    se=draws.std(axis=0,ddof=1)
    assert np.isfinite(se).all() and (se>0).all()
    q=np.quantile(np.max(abs((draws-mu)/se),axis=1),.95)
    return [dict(market=m,case=case,mean=mu[j],low=mu[j]-q*se[j],high=mu[j]+q*se[j],block=block)
            for j,(m,case) in enumerate(panel.columns)]


def monthly(out):
    f=pd.read_csv(out/"MESI.csv")
    f["delta"]=f.U61_PAIR-f.NATIVO_PAIR
    results=[];common=[];ics=[]
    for (period,lag),g in f.groupby(["period","lag"]):
        aligned=g.pivot(index="month",columns="market",values="delta").dropna()
        for market in aligned:
            common.append(dict(period=period,lag=lag,market=market,**describe(aligned[market])))
        for m,s in g.groupby("market"):
            key=dict(period=period,lag=lag,market=m)
            ics.append(dict(key,dates=len(s),median_eligible=s.eligible.median(),median_measured=s.measured.median(),
                            ic=s.ic.mean(),ic_common=s.ic_common.mean(),ic_native=s.ic_native.mean(),
                            ic_total=s.ic_total.mean(),boundary_ties=s.boundary_tie.sum()))
            for method,control in [("U61","NATIVO"),("U61","MOM_TOTALE"),("U61","U44_TITOLARI"),
                                   ("U61_IN_TOP10","NATIVO")]:
                for role in ("A","B","PAIR"):
                    results.append(dict(key,method=method,control=control,role=role,
                        **describe(s[f"{method}_{role}"]-s[f"{control}_{role}"])))
    pd.DataFrame(results).to_csv(out/"SINTESI_MESI.csv",index=False)
    pd.DataFrame(common).to_csv(out/"MESI_COMUNI.csv",index=False)
    pd.DataFrame(ics).to_csv(out/"CORRELAZIONI_DI_RANGO.csv",index=False)
    panel=f[f.period.eq("STORIA")].pivot(index="month",columns=["market","lag"],values="delta")
    return [dict(test="MENSILE",**r) for r in interval(panel,6,610)]


def announcements(out):
    raw=pd.read_csv(out/"EVENTI.csv")
    f=raw[raw.usable].copy()
    rows=[]; interval_panel={}; common=[]
    for (period,m),g in f.groupby(["period","market"]):
        for horizon in ("PRE","REAZIONE","POST5","POST5_LAG"):
            for control in ("NATIVO","NATIVO_COPERTO"):
                for role in ("A","B","PAIR"):
                    g=g.set_index("date",drop=False)
                    diff=g[f"{horizon}_SHOCK_{role}"]-g[f"{horizon}_{control}_{role}"]
                    rows.append(dict(period=period,market=m,horizon=horizon,control=control,role=role,
                                     signals=len(g),same_pair=int(g.identical.sum()),**describe(diff)))
                    if period=="STORIA" and role=="PAIR" and control=="NATIVO" and horizon.startswith("POST"):
                        interval_panel[m,horizon]=diff
    for period,g in f.groupby("period"):
        for h in ("REAZIONE","POST5","POST5_LAG","PRE"):
            delta=g[f"{h}_SHOCK_PAIR"]-g[f"{h}_NATIVO_PAIR"]
            panel=g.assign(delta=delta).pivot(index="date",columns="market",values="delta").dropna()
            for m in panel:
                common.append(dict(period=period,market=m,horizon=h,**describe(panel[m])))
    pd.DataFrame(common).to_csv(out/"EVENTI_COMUNI.csv",index=False)
    pd.DataFrame(rows).to_csv(out/"SINTESI_EVENTI.csv",index=False)
    return [dict(test="EVENTI",**r) for r in interval(pd.DataFrame(interval_panel).sort_index(),3,612)]


if __name__=="__main__":
    cli=argparse.ArgumentParser();cli.add_argument("--out",type=Path,required=True);opt=cli.parse_args()
    pd.DataFrame(monthly(opt.out)+announcements(opt.out)).to_csv(opt.out/"INTERVALLI.csv",index=False)
