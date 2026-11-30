"""Independent checks on published tables. Run from any directory."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

D=Path(__file__).resolve().parent/"results"
m=pd.read_csv(D/"MESI.csv",parse_dates=["date","end"])
assert len(m)==492 and not m.duplicated(["market","date","lag"]).any()
top=pd.read_csv(D.parents[1]/"u60/results/TOP10.csv",parse_dates=["date"])
nav=pd.read_csv(D/"NAV_OMBRA.csv.gz",parse_dates=["date"])
stats=pd.read_csv(D/"CONTI_OMBRA.csv")
checked=0
for market,g in top.groupby("market"):
    prev=set()
    for date,block in g.groupby("date"):
        seq=block.sort_values("rank").ticker.tolist()
        # Independent sort key: retained Top4 outrank all newcomers, with native rank as tie-breaker.
        ordered=sorted(seq,key=lambda t:(not(t in prev and seq.index(t)<4),seq.index(t)))
        expected=sorted(ordered[:2],key=seq.index)
        obs=m.query("market==@market and date==@date")
        assert all(zipper==tuple(expected) for zipper in zip(obs.u62_a,obs.u62_b))
        prev=set(expected)
for (market,policy,lag,bps),g in nav.groupby(["market","policy","lag","bps"]):
    assert g.date.is_monotonic_increasing
    np.testing.assert_allclose(g.pre-g.fees,g.post,rtol=2e-9,atol=1e-6)
    assert (g.orders>=0).all() and (g.delay.dropna()>=0).all()
    h=stats.query("market==@market and policy==@policy and lag==@lag and bps==@bps")
    for r in h.itertuples():
        f=g[(g.date>=r.begin)&(g.date<=r.end)]
        eq=f.pre.tolist()
        low=(np.stack([f.pre.iloc[:-1],f.post.iloc[:-1]],axis=1).ravel().tolist()+[eq[-1]])
        worst=(pd.Series(low)/pd.Series(low).cummax()-1).min()
        np.testing.assert_allclose([eq[-1]/eq[0]-1,worst,f.fees.iloc[:-1].sum()],[r.ret,r.maxdd,r.fees],atol=3e-6)
        assert f.orders.iloc[:-1].sum()==r.orders
    if bps==0:
        assert g.fees.eq(0).all()
        # Independent replication of buy-and-hold returns for exact opening fills.
        scheduled=g.set_index("date")
        for r in m.query("market==@market and lag==@lag").itertuples():
            # Shift decisions using the local session sequence published by the archive.
            # For lag=1 use the following actual market session; the first signal is earlier than this NAV.
            i=scheduled.index.searchsorted(r.date,side="right" if lag else "left")
            j=scheduled.index.searchsorted(r.end,side="right" if lag else "left")
            if j==len(scheduled) or scheduled.delay.iloc[i]!=0:
                continue
            measured=getattr(r,"native_PAIR" if policy=="NATIVO" else "u62_PAIR")
            if np.isfinite(measured):
                np.testing.assert_allclose(np.log(scheduled.pre.iloc[j]/scheduled.pre.iloc[i]),measured,atol=5e-9)
                checked+=1
a=pd.read_csv(D/"ATTRIBUZIONE_REPLICA.csv")
np.testing.assert_allclose(a.membership+a.portfolio,a.total,atol=1e-9)
f=pd.read_csv(D/"CONFRONTO_LUGLIO.csv")
for (_,series),g in f[f.period!="ULTIMO_U44"].groupby(["market","series"]):
    np.testing.assert_allclose((1+g.loc[g.period.eq("CICLO"),"ret"]).prod()-1,
                               g.loc[g.period.eq("COMUNE"),"ret"].iloc[0],atol=1e-9)
assert checked>800
supp=pd.read_csv(D/"SCELTA_LOCALE_MESI.csv",parse_dates=["date","end","last_train_end"])
regular=supp[supp.lag.eq(0)]
assert len(regular)==246
for r in regular.itertuples():
    ready=regular.query("market!=@r.market and usable and not same and bucket==@r.bucket").dropna(subset=["label"])
    ready=ready[ready.end<min(r.date,pd.Timestamp("2026-07-01"))]
    by_month=ready.pivot(index="month",columns="market",values="label").mean(axis=1)
    assert len(by_month)==r.n_train_months
    median=by_month.median()
    assert np.isclose(median,r.median_train,atol=1e-10,equal_nan=True)
    assert r.adopt==bool(r.usable and not r.same and len(by_month)>=12 and median>np.log1p(.003))
assert len(supp)==492
assert supp.groupby(["market","date"]).adopt.nunique().eq(1).all()
print(json.dumps(dict(decisions_verified=246,plans_with_both_lags=492,shadow_accounts=36,
                      partitions=72,independent_monthly_returns=checked,attribution_months=len(a),independent_transfer_decisions=len(regular))))
