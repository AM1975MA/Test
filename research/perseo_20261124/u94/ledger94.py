"""One opening-price ledger for investable strategies and historical counterfactuals."""
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd
from panel import BM,PROJECT
from bars import INPUT,from_csv
sys.path.insert(0,str(PROJECT/'u24'))
from broker_cost import solve_budget


def feed(market,cache,inputs):
    with np.load(cache/(market+'.npz')) as file:
        dates=pd.DatetimeIndex(file['dates'])
        names=pd.Index(file['names'])
        opening=pd.DataFrame(file['open'],index=dates,columns=names)
        close=pd.DataFrame(file['close'],index=dates,columns=names)
    if market=='EU':
        # Removed legacy lines are accessible only to the counterfactual using U90 pairs.
        pre='eu_original_retest_20261031/inputs/eu/source_v4/input/EU165_SPECIALISTS_20261029/prices/'
        old=pd.read_csv(PROJECT/'u90/risultati/SEGNALI_EU.csv')
        orders=pd.read_csv(PROJECT/'u90/risultati/ORDINI_EU.csv.gz',usecols=['ticker','method'])
        missing=(set(old.a.dropna())|set(old.b.dropna())|set(orders.loc[orders.method.eq('MOMENTUM_2020'),'ticker']))-set(names)
        with (ZipFile(next(inputs.rglob(INPUT['base'][0]))) as base,
              ZipFile(next(inputs.rglob(INPUT['tail'][0]))) as tail,
              ZipFile(next(inputs.rglob(INPUT['overlap'][0]))) as overlap):
            for ticker in sorted(missing):
                past=from_csv(base,pre+ticker+'.csv').rename(columns=str.lower).loc[:'2026-07-01']
                extra=from_csv(tail,'quotes/EU_'+ticker+'.csv')
                over=from_csv(overlap,'overlap/EU_'+ticker+'.csv').loc[:'2026-07-01']
                conversion=(extra.adj_close/extra.Close*extra.bridge_scale_only).ffill().shift()
                bridge=(past.close/over.Close).dropna()
                oo=extra.Open*conversion.fillna(bridge.iloc[-1])
                cc=extra.adj_close*extra.bridge_scale_only
                opening[ticker]=pd.concat([past.open,oo]).where(lambda s:s>0)
                close[ticker]=pd.concat([past.close.where(past.volume>0),cc.where(extra.Volume>0)])
    return opening,close


def simulate(opening,close,plans,start,end,bps,lag,record=False):
    symbols=sorted(({r.a for r in plans}|{r.b for r in plans})-{''})
    before=opening.index.get_loc(start)
    after=opening.index.get_loc(end)
    days=opening.index[before:after+1]
    obs=opening[symbols].iloc[before:after+1].to_numpy()
    marks=opening[symbols].fillna(close[symbols].ffill().shift()).iloc[before:after+1].to_numpy()
    mapping={t:i for i,t in enumerate(symbols)}
    orders_by_day={}
    for r in plans:
        index=opening.index.get_loc(r.date)-before+lag
        if not 0<=index<len(days)-1:
            continue
        w=np.zeros(len(symbols))
        for t,weight in [(r.a,r.wa),(r.b,r.wb)]:
            if t:
                w[mapping[t]]+=weight
        assert w.min(initial=0)>=0 and w.sum()<=1+1e-12
        orders_by_day[index]=w
    qty=np.zeros(len(symbols))
    cash=10000.
    target=None
    nav=[];orders=[];blocked=0
    for i,day in enumerate(days):
        mark=marks[i]
        assert np.isfinite(mark[qty>0]).all()
        current=qty*np.nan_to_num(mark)
        equity=cash+current.sum()
        nav.append(equity)
        if i==len(days)-1:
            break
        if i in orders_by_day:
            target=orders_by_day[i]
        if target is None:
            continue
        need=(target>0)|(qty>1e-10)
        if (~np.isfinite(obs[i,need])).any():
            blocked+=1
            continue
        if len(symbols)==0:
            target=None
            continue
        post,cost,_=solve_budget(equity,current,target,1.,bps/10000)
        diff=post*target-current
        ix=np.flatnonzero(abs(diff)>max(1e-12,equity*1e-10))
        costcheck=0.
        for j in ix:
            fee=1.+abs(diff[j])*bps/10000
            cash-=diff[j]+fee
            qty[j]+=diff[j]/obs[i,j]
            costcheck+=fee
            orders.append((day,symbols[j],float(obs[i,j]),float(diff[j]),fee))
        qty[abs(qty)<1e-10]=0.
        assert abs(cost-costcheck)<1e-6 and cash>=-2e-6 and qty.min(initial=0)>-1e-8
        assert abs(cash+np.dot(qty,np.nan_to_num(mark))-equity+cost)<2e-6
        target=None
    orders=pd.DataFrame(orders,columns=['date','ticker','price','notional','fee'])
    if record:
        # Reconstruct the entire pretrade path from the persistent order list.
        delta=np.zeros_like(marks)
        flow=np.zeros(len(days))
        for r in orders.itertuples():
            i=days.get_loc(r.date);j=mapping[r.ticker]
            delta[i,j]+=r.notional/r.price
            flow[i]-=r.notional+r.fee
        replay=10000+flow.cumsum()[:-1]+np.sum(delta.cumsum(axis=0)[:-1]*np.nan_to_num(marks[1:]),axis=1)
        np.testing.assert_allclose(nav[1:],replay,rtol=0,atol=2e-5)
    return pd.Series(nav,index=days),orders,blocked


def summary(nav,orders):
    years=(nav.index[-1]-nav.index[0]).days/365.2425
    count=(orders.date>=nav.index[0])&(orders.date<nav.index[-1])
    o=orders[count]
    return dict(start=nav.index[0],end=nav.index[-1],cagr=(nav.iloc[-1]/nav.iloc[0])**(1/years)-1,
                maxdd=(nav/nav.cummax()-1).min(),orders=len(o),fees=o.fee.sum(),
                turnover=(o.notional.abs()/o.date.map(nav)).sum()/(2*years))
