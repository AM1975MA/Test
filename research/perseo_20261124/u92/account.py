"""One common equal-weight execution account for the upstream selection test."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from bars import MARKETS
from retrain import OUT,CUT
from evidence import intervals, decisions


def replay(market,bars,plan,bps,lag):
    dates,names,o,c=bars
    lookup=pd.Index(names)
    start=dates.get_loc(plan.date.iloc[0])
    stop=dates.get_loc(plan.end.iloc[-1])
    schedule={dates.get_loc(row.date)+lag:row for row in plan.itertuples()}
    fee=bps/10000
    cash=100000.
    shares=np.zeros(len(names))
    last=np.full(len(names),np.nan)
    pending=set()
    desired=[]
    nav=[]
    orders=[]
    for i in range(start,stop+1):
        today=o[i]
        mark=np.where(np.isfinite(today),today,last)
        assert np.isfinite(mark[shares>0]).all()
        before=cash+np.nansum(shares*mark)
        fees=0.
        amount=0.
        unavailable=0
        if i in schedule:
            row=schedule[i]
            desired=[lookup.get_loc(t) for t in (row.a,row.b) if pd.notna(t)]
            target=np.zeros(len(names))
            assert len(desired) in (0,2)
            target[desired]=.5*before
            pending=set(np.flatnonzero((shares>0)&(target==0)&~np.isfinite(today)))
            wants=target-shares*np.nan_to_num(mark)
            sell=np.flatnonzero((wants<-.00001)&np.isfinite(today))
            buy=np.flatnonzero((wants>.00001)&np.isfinite(today))
            unavailable=sum(not np.isfinite(today[j]) for j in desired)
        else:
            sell=[j for j in sorted(pending) if np.isfinite(today[j])]
            wants=-shares*np.nan_to_num(mark)
            buy=[]
            pending-=set(sell)
        for j in sell:
            trade=min(-wants[j],shares[j]*today[j])
            cost=fee*trade+1.
            if trade<=cost:
                if j not in desired:
                    pending.add(j)
                continue
            shares[j]=max(0.,shares[j]-trade/today[j]) if wants[j]+shares[j]*today[j]>.00001 else 0.
            cash+=trade-cost
            fees+=cost
            amount+=trade
            orders.append((dates[i],names[j],-trade,cost))
        if len(buy):
            factor=min(1.,max(0.,cash-len(buy))/(wants[buy].sum()*(1+fee)))
            for j in buy:
                trade=wants[j]*factor
                if trade<.00001:
                    continue
                cost=fee*trade+1.
                shares[j]+=trade/today[j]
                cash-=trade+cost
                fees+=cost
                amount+=trade
                orders.append((dates[i],names[j],trade,cost))
        value=cash+np.nansum(shares*mark)
        if abs(before-fees-value)>1e-5 or cash<-.0001:
            raise ValueError(f'Ledger inconsistency {market} {dates[i]} {bps=} {lag=} {before=} {fees=} {value=} {cash=} {buy=} {sell=}')
        nav.append((dates[i],before,value,fees,amount,unavailable,(~np.isfinite(today)&(shares>0)).sum()))
        last=np.where(np.isfinite(c[i]),c[i],mark)
    n=pd.DataFrame(nav,columns=['date','pre','nav','fees','traded','missed_buy','stale_marks']).set_index('date')
    orders=pd.DataFrame(orders,columns=['date','ticker','notional','cost'])
    assert np.isclose(orders.cost.sum(),n.fees.sum())
    points=np.r_[100000.,n.nav]
    years=(n.index[-1]-n.index[0]).days/365.25
    m=plan[['date','end']].copy()
    m['net']=n.pre.reindex(m.end).to_numpy()/n.pre.reindex(m.date).to_numpy()-1
    assert np.isclose((1+m.net).prod(),n.nav.iloc[-1]/100000.)
    stats=dict(months=len(plan),start=n.index[0],end=n.index[-1],cagr=(points[-1]/points[0])**(1/years)-1,
               maxdd=(points/np.maximum.accumulate(points)-1).min(),fees=n.fees.sum(),orders=len(orders),
               turnover_year=(n.traded/n.pre).sum()/(2*years),missed_buys=int(n.missed_buy.sum()),stale_marks=int(n.stale_marks.sum()))
    return stats,m,orders


def run(cache):
    d=decisions()
    d=d[d.end.notna()]
    before=d[d.model.eq('base') & d.date.lt(CUT)]
    after=d[d.model.eq('distinto') & d.date.ge(CUT)]
    d=pd.concat([d,pd.concat([before,after]).assign(model='base_poi_distinto')])
    records=[];monthly=[];logs=[]
    for market in MARKETS:
        with np.load(cache/(market+'.npz')) as file:
            bars=pd.DatetimeIndex(file['dates']),file['names'],file['open'],file['close']
        for period in ['full','confirm']:
            for method in ['U91','base','selezionato','tutte','faber','ET_base','ET_selezionato','compatto','ET_compatto','distinto','ET_distinto','base_poi_distinto']:
                if period=='full' and method in ('selezionato','ET_base','ET_selezionato','compatto','ET_compatto','distinto','ET_distinto'):
                    continue
                plan=d[(d.market==market)&(d.model==method)].sort_values('date')
                if period=='confirm':
                    plan=plan[plan.date>=CUT]
                assert len(plan)==(34 if period=='confirm' else 82)
                for bps,lag in [(15,0),(30,0),(15,1),(30,1)]:
                    labels=dict(market=market,period=period,model=method,bps=bps,lag=lag)
                    metrics,months,orders=replay(market,bars,plan,bps,lag)
                    records.append({**labels,**metrics})
                    monthly.append(months.assign(**labels))
                    if period=='confirm' and (bps,lag)==(15,0):
                        logs.append(orders.assign(**labels))
    month=pd.concat(monthly)
    month.to_csv(OUT/'rendimenti_mensili.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.10g')
    pd.concat(logs).to_csv(OUT/'ordini_conferma.csv.gz',index=False,compression={'method':'gzip','mtime':0},float_format='%.9g')
    pd.DataFrame(records).to_csv(OUT/'conti.csv',index=False)
    include=month.query("period=='confirm' and bps==15 and lag==0").copy()
    include['month']=include.date.dt.to_period('M')
    groups=[]
    for name in ['base','U91','ET_base']:
        h=include[include.model.isin(['selezionato','ET_selezionato','compatto','ET_compatto','distinto','ET_distinto'])].merge(include[include.model.eq(name)],on=['market','month'],suffixes=('','_ref'))
        h['delta']=h.net-h.net_ref
        groups.append(intervals(h,['market','model']).assign(parent=name))
    pd.concat(groups).to_csv(OUT/'incertezza_conto.csv',index=False)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    run(parser.parse_args().cache)
