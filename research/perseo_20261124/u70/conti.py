"""Replay self-financing a due ETF delle graduatorie U69 già congelate."""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0,str(PROJECT/"u62"))
from review62 import drawdown, post_fee_weights, prices, shadow

INITIAL = 10_000.
SCENARIOS = ((0,0), (15,0), (15,1), (30,0), (30,1))
SOURCE = PROJECT/"u69/results"


def valuation_path(daily, opening_ledger=False):
    """Mark each held day and final U69 execution without taking the next position."""
    if opening_ledger:
        values = daily.iloc[:-1][["pre","post"]].to_numpy().ravel()
        index = np.repeat(daily.date.iloc[:-1].values,2)
    else:
        values = np.r_[daily.pre.iloc[0],daily.close_nav.iloc[:-1]]
        index = np.r_[daily.date.iloc[0].to_datetime64(),daily.date.values[:-1]]
    return np.r_[values,daily.pre.iloc[-1]], np.r_[index,daily.date.iloc[-1].to_datetime64()]


def measures(daily, period):
    values, dates = valuation_path(daily)
    at = int(np.argmin(values / np.maximum.accumulate(values)))
    peak = int(np.argmax(values[:at+1]))
    growth = values[-1] / values[0]
    years = (daily.date.iloc[-1]-daily.date.iloc[0]).days/365.25
    return dict(period=period, start=daily.date.iloc[0], end=daily.date.iloc[-1],
                initial=values[0], final=values[-1], cumulative=growth-1,
                cagr=growth**(1/years)-1 if years>=1 else np.nan,
                maxdd=drawdown(values), peak=pd.Timestamp(dates[peak]), trough=pd.Timestamp(dates[at]),
                execution_mark_dd=drawdown(valuation_path(daily,True)[0]),
                orders=int(daily.orders.sum()), fees=daily.fees.sum(),
                stale_days=int((daily.stale>0).sum()),max_stale=int(daily.stale.max()))


def replay(market, dates, names, execution, close, picks, bps, lag):
    shares = pd.Series(dtype=float)
    wealth = INITIAL
    events, days = [], []
    for row in picks.itertuples():
        i,j = dates.get_indexer([row.date,row.end])+lag
        assert dates[i-lag]==row.date and dates[j-lag]==row.end
        assert row.active and row.complete and row.A!=row.B and row.cluster_A!=row.cluster_B
        target = pd.Index([row.A,row.B])
        two = names.get_indexer(target)
        all_ids = shares.index.union(target)
        px = pd.Series(execution[i,names.get_indexer(all_ids)],index=all_ids)
        assert np.isfinite(px).all() and (px>0).all()
        current = shares.reindex(all_ids,fill_value=0.)*px
        if len(shares):
            np.testing.assert_allclose(current.sum(),wealth,atol=2e-7,rtol=0.)
        new, fee, orders, turnover = post_fee_weights(current.to_numpy(),all_ids.isin(target),wealth,bps)
        shares = (pd.Series(new,index=all_ids).loc[target]/px.loc[target])
        ends = execution[j,two]
        assert np.isfinite(ends).all() and (ends>0).all()
        gross = (ends/px.loc[target].to_numpy()).mean()-1
        np.testing.assert_allclose(row.pair_return,gross,rtol=2e-10,atol=1e-11)
        finish = float(ends@shares)
        np.testing.assert_allclose(finish,(wealth-fee)*(1+gross),rtol=1e-11)
        marks = close[i:j,two].copy()
        opened = execution[i:j,two].copy()
        # Last real close after a local holiday. Start with the price actually paid.
        final_mark = pd.DataFrame(np.vstack([px.loc[target].to_numpy(),marks])).ffill().to_numpy()[1:]
        premark = pd.DataFrame(np.vstack([px.loc[target].to_numpy(),opened])).ffill().to_numpy()[1:]
        assert np.isfinite(final_mark).all() and np.isfinite(premark).all()
        nav_close = final_mark@shares
        nav_post = premark@shares
        nav_pre = nav_post.copy()
        nav_pre[0] = wealth
        day=pd.DataFrame(dict(date=dates[i:j],pre=nav_pre,post=nav_post,close_nav=nav_close,
                              fees=0.,orders=0,stale=(~np.isfinite(marks)).sum(axis=1)))
        day.loc[0,['fees','orders']]=[fee,orders]
        days.append(day)
        events.append(dict(date=row.date,entry=dates[i],exit=dates[j],A=row.A,B=row.B,
                           gross=gross,net=finish/wealth-1,fees=fee,orders=orders,
                           traded=turnover,opening_wealth=wealth,ending_wealth=finish))
        wealth=finish
    days.append(pd.DataFrame([dict(date=dates[j],pre=wealth,post=wealth,close_nav=wealth,
                                   fees=0.,orders=0,stale=0)]))
    daily=pd.concat(days,ignore_index=True)
    assert daily.date.is_unique and daily.date.is_monotonic_increasing
    returns=pd.DataFrame(events)
    assert len(returns)==34 and (returns.entry.iloc[1:].to_numpy()==returns.exit.iloc[:-1].to_numpy()).all()
    np.testing.assert_allclose(np.prod(1+returns.net),wealth/INITIAL)
    # Independent U62 daily execution ledger, including fees on changes in weight.
    plans=[(row.date,row.end,(row.A,row.B),(row.A,row.B)) for row in picks.itertuples()]
    check=shadow(market,dates,names.to_numpy(),execution,plans,"NATIVO",bps,lag)
    np.testing.assert_array_equal(check.date,daily.date)
    np.testing.assert_allclose(check[['pre','post','fees','orders']],daily[['pre','post','fees','orders']],atol=3e-7,rtol=1e-11)
    assert check.skipped.sum()==0 and check.delay.dropna().eq(0).all()
    return daily,returns


def run(inputs,tr_file,out):
    picks = pd.concat([pd.read_csv(SOURCE/f, parse_dates=['date','end'])
                       for f in ('MESI.csv','ADATTIVO_MESI.csv')],ignore_index=True)
    assert len(picks)==1224 and not picks.duplicated(['market','model','date','lag']).any()
    daily_all,monthly_all,summary=[],[],[]
    for market,universe in picks.groupby('market'):
        if market=='TR':
            with np.load(tr_file) as book:
                dates=pd.DatetimeIndex(book['dates'])
                ids=book['names']
                execution=close=book['close']
        else:
            dates,ids,execution,close=prices(market,inputs,Path('cache_tr'))
        # Keeping only tickers involved in the replay also accelerates independent checks.
        active=sorted(set(universe.A)|set(universe.B))
        columns=pd.Index(ids).get_indexer(active)
        assert (columns>=0).all()
        names=pd.Index(active)
        execution=execution[:,columns]
        close=close[:,columns]
        for (model,lag),plan in universe.groupby(['model','lag']):
            plan=plan.sort_values('date')
            for bps,required_lag in SCENARIOS:
                if lag!=required_lag:
                    continue
                tag=dict(market=market,model=model,bps=bps,lag=lag)
                daily,monthly=replay(market,dates,names,execution,close,plan,bps,lag)
                monthly_all.append(monthly.assign(**tag))
                if (bps,lag)==(15,0):
                    daily_all.append(daily.assign(**tag))
                boundary=monthly.loc[monthly.date.dt.to_period('M').eq('2026-07'),'entry'].item()
                for period,sub in [('34_MESI',daily),('LUG_OTT',daily[daily.date>=boundary])]:
                    summary.append(dict(**tag,**measures(sub,period)))
    out.mkdir(exist_ok=True,parents=True)
    frame=pd.DataFrame(summary)
    base=frame[frame.model.eq('BASE')][['market','bps','lag','period','cagr','maxdd','cumulative']]
    paired=frame.merge(base,on=['market','bps','lag','period'],suffixes=('','_base'),validate='many_to_one')
    for col in ['cagr','maxdd','cumulative']:
        paired['delta_'+col]=paired[col]-paired[col+'_base']
    paired.to_csv(out/'SINTESI.csv',index=False,float_format='%.12g')
    pd.concat(monthly_all,ignore_index=True).to_csv(out/'MESI.csv.gz',index=False,float_format='%.12g',
                                                compression={'method':'gzip','mtime':0})
    pd.concat(daily_all,ignore_index=True).to_csv(out/'NAV_GIORNALIERO.csv.gz',index=False,float_format='%.12g',
                                                compression={'method':'gzip','mtime':0})


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--inputs',required=True,type=Path)
    parser.add_argument('--tr-prezzi',required=True,type=Path)
    parser.add_argument('--out',default=HERE/'results',type=Path)
    args=parser.parse_args()
    run(args.inputs,args.tr_prezzi,args.out)
