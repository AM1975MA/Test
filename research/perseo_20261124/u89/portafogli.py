"""Eseguiti alle sole aperture osservate. Cassa non remunerata, massimo due posizioni."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from archivi_u89 import OUT, BEGIN, END, MARKETS, bars, u75, metrics, save

def account(op,plans,initial,bps,lag):
    # Expire any unexecuted plan at the next signal. A missing print delays
    # the whole basket; it never becomes a retrospective selection criterion.
    op=op.loc[BEGIN:END]
    positions={}; cash=initial; orders=[]; values=[]; pending=None
    intents={}
    for day,rows in plans.groupby('date'):
        loc=op.index.get_loc(day)+lag
        if loc>=len(op):continue
        intents[op.index[loc]]=(day,dict(rows.loc[rows.weight>0,['ticker','weight']].itertuples(index=False,name=None)))
    selection=set(plans.ticker)
    prints=op.loc[:,sorted(selection)]
    carried=prints.ffill()
    for i,day in enumerate(op.index):
        mark=carried.iloc[i]
        value=cash+sum(q*mark[t] for t,q in positions.items())
        assert np.isfinite(value) and value>0
        if day in intents:pending=intents[day]
        fees=0.
        if pending is not None and i+1<len(op):
            origin,weights=pending
            ids=sorted(set(positions)|set(weights))
            px=prints.loc[day,ids].to_numpy(dtype=float)
            if np.isfinite(px).all() and (px>0).all():
                held=np.array([positions.get(t,0.) for t in ids])*px
                w=np.array([weights.get(t,0.) for t in ids])
                net=value
                for _ in range(50):
                    target=net*w; delta=target-held; active=abs(delta)>1e-8
                    fees=active.sum()+bps/10000*abs(delta[active]).sum()
                    updated=value-fees
                    if abs(updated-net)<1e-9:break
                    net=updated
                else:raise ArithmeticError('commissioni')
                for j in np.flatnonzero(active):
                    orders.append((origin,day,ids[j],px[j],delta[j],1+bps/10000*abs(delta[j])))
                cash-=delta.sum()+fees
                positions={t:target[j]/px[j] for j,t in enumerate(ids) if target[j]>1.e-8}
                assert len(positions)<=2 and cash>=-1.e-6
                np.testing.assert_allclose(cash+sum(q*mark[t] for t,q in positions.items()),value-fees,atol=2e-6,rtol=0.)
                pending=None
        values.append((day,value,cash,fees,pending is not None))
    nav=pd.DataFrame(values,columns=['date','nav','cash_post','fees','posticipato']).set_index('date')
    trades=pd.DataFrame(orders,columns=['segnale','date','ticker','price','notional','fee'])
    return nav,trades

def headroom(op,market):
    plans=pd.read_csv(OUT.parent.parent/'u75/SEGNALI.csv',parse_dates=['date']).query('market==@market and bps==15').sort_values('date')
    records=[]
    for j in range(len(plans)-1):
        p=plans.iloc[j];d=p.date;end=plans.iloc[j+1].date
        if pd.isna(p.a) or pd.isna(p.b): continue
        prices=op.loc[[d,end],[p.a,p.b]]
        if prices.isna().any().any():continue
        a,b=(prices.iloc[1]/prices.iloc[0]-1).values
        pair=.5*(a+b)
        records.append(dict(market=market,date=d,end=end,a=p.a,b=p.b,ret_a=a,ret_b=b,pair=pair,
                            scelta=max(a,b)-pair,tempo=max(0.,-pair)))
    return pd.DataFrame(records)

def main(cache,raw_target=False):
    suffix='_RENDIMENTO' if raw_target else ''
    plans=pd.read_csv(OUT/f'PIANI{suffix}.csv',parse_dates=['date'])
    accounts=[]; all_orders=[]; totals=[]; margins=[]
    for market in MARKETS:
        op,_=bars(cache,market)
        benchmark=u75(market).loc[BEGIN:END]
        margins.append(headroom(op,market))
        for method,group in plans[plans.market.eq(market)].groupby('method'):
            for bps,lag in [(15,0),(30,0),(15,1),(30,1)]:
                nav,orders=account(op,group,benchmark.iloc[0],bps,lag)
                assert nav.index.equals(benchmark.index)
                meta=dict(market=market,method=method,bps=bps,lag=lag)
                accounts.append(nav.reset_index().assign(**meta));all_orders.append(orders.assign(**meta))
                for label,start,stop in [('tutto',BEGIN,END),('2022–23',BEGIN,'2023-12-31'),('dal 2024','2024-01-01',END)]:
                    a,draw=metrics(nav.nav.loc[start:stop]);b,db=metrics(benchmark.loc[start:stop])
                    totals.append(dict(**meta,period=label,cagr=a,maxdd=draw,cagr_u75_standard=b,dd_u75_standard=db))
    save(pd.DataFrame(totals),f'SINTESI{suffix}.csv')
    save(pd.concat(accounts),f'NAV{suffix}.csv.gz');save(pd.concat(all_orders),f'ORDINI{suffix}.csv.gz')
    if not raw_target:save(pd.concat(margins),'MARGINE_TEORICO.csv')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('--rendimento',action='store_true');a=p.parse_args()
    main(a.cache,a.rendimento)
