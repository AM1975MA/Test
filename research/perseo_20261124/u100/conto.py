"""Nonlevered monthly execution with daily valuation, explicit missing-open handling and fees."""
import numpy as np
import pandas as pd
from rischio import calendar


def simulate(hist, opening, market, out):
    choices=pd.read_csv(out/"scelte.csv.gz",parse_dates=["origine"])
    cal=calendar(market,hist.dates)
    cal=cal[cal.year>=2020]
    if len(cal)<2:
        return
    lo,hi=hist.dates.get_indexer([cal[0],cal[-1]])
    months=set(cal)
    paths=[]; audit=[]
    for (model,kind), targets in choices.groupby(["modello","scelta"]):
        orders={d:(hist.tickers.get_indexer(g.ticker),g.peso.to_numpy()) for d,g in targets.groupby("origine")}
        n=len(hist.tickers)
        shares=np.zeros(n); cash=1.
        last=np.full(n,np.nan); pending=np.zeros(n,bool)
        stale=np.zeros(n,int)
        for t in range(lo,hi+1):
            day=hist.dates[t]; op=opening[t]; cl=hist.close[t]
            quoted=np.isfinite(op)&(op>0)
            marks=np.where(quoted,op,last)
            held=shares>1e-14
            assert np.isfinite(marks[held]).all()
            values=np.where(held,shares*marks,0)
            start=cash+values.sum()
            bought=sold=0.;missbuy=misssell=0
            is_signal=day in orders and t<hi
            if is_signal:
                ids,weights=orders[day]
                intended=np.zeros(n)
                intended[ids]=weights*start
                sale=np.maximum(values-intended,0)
                pending=(~quoted)&held&(intended==0)
                misssell=int(np.sum((sale>1e-10)&~quoted))
                to_buy=np.maximum(intended-values,0)
                missbuy=int(np.sum((to_buy>1e-10)&~quoted))
                to_buy[~quoted]=0
            else:
                sale=np.where(pending,values,0)
                to_buy=np.zeros(n)
            do=(sale>0)&quoted
            if do.any():
                shares[do]-=sale[do]/op[do]
                shares[do]=np.maximum(shares[do],0)
                sold=sale[do].sum()
                cash+=sold*(1-.0015)
                pending[do]=False
            if to_buy.sum()>0:
                factor=min(1.,max(0.,cash)/(to_buy.sum()*(1+.0015)))
                do=to_buy>0
                shares[do]+=factor*to_buy[do]/op[do]
                bought=factor*to_buy.sum()
                cash-=bought*(1+.0015)
            assert cash>=-1e-10 and shares.min()>=-1e-12
            last=np.where(np.isfinite(cl),cl,np.where(quoted,op,last))
            stale=np.where(np.isfinite(cl)|quoted,0,stale+1)
            held=shares>1e-14
            nav=cash+np.sum(shares[held]*last[held])
            # Terminal observation is at the scheduled opening; excludes that day's intraday move.
            paths.append((day,model,kind,start if t==hi else nav,start,(bought+sold)/start,
                          .0015*(bought+sold)/start,len(np.flatnonzero(held)),missbuy,misssell,
                          np.max(stale[held],initial=0),cash/(nav if nav else 1)))
            if day in months:
                audit.append((day,model,kind,start,is_signal))
    pd.DataFrame(paths,columns="data modello scelta nav apertura turnover costi posizioni acquisti_mancanti vendite_mancanti staleness_massima quota_cash".split()).to_csv(out/"nav.csv.gz",index=False,float_format="%.14g")
    pd.DataFrame(audit,columns="data modello scelta apertura segnale".split()).to_csv(out/"aperture.csv.gz",index=False,float_format="%.14g")
