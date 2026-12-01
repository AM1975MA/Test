"""Confronto appaiato tra U44, U74 e cinque metodi di gestione dell'esposizione."""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from dati import HERE, PROJECT, JULY, MARKETS, curves, read, write
from studio import COMPLETE, INITIAL, START, stats

NEW=('MERCATO','FORZA','VOLATILITA','RESIDUI','APPRESO','CONFERMA')
METHODS=('U44','U74',*NEW,'SOLO_TICKER')
FULL=(1.,0.); CASH=(.5,0.); BROAD=(.5,.5)


@dataclass(frozen=True)
class Scenario:
    name:str
    fee:int
    delay:int


CASES=[Scenario('BASE',15,0),Scenario('DOPPIO',30,0),Scenario('RITARDO',15,1),Scenario('STRESS',30,1)]


def targets(row):
    chosen={m:FULL for m in METHODS}
    if not row.corr>=.8:
        return chosen
    chosen['U74']=CASH
    if np.isfinite(row.broad_trend):
        chosen['MERCATO']=BROAD if row.broad_trend>0 else CASH
    if not row.confirmed:
        chosen['CONFERMA']=chosen['MERCATO']
    if not row.confirmed_exact:
        chosen['SOLO_TICKER']=chosen['MERCATO']
    if row.relative<=0:
        chosen['FORZA']=CASH
    if row.vol_ratio>=1.25:
        chosen['VOLATILITA']=CASH
    if row.residual_corr>=.6:
        chosen['RESIDUI']=CASH
    if row.estimate>.0025:
        chosen['APPRESO']=CASH
    return chosen


def planned(signals, dates, method, delay):
    rules={}
    for r in signals.itertuples():
        i=dates.get_loc(r.date)+delay
        if i<len(dates):
            rules[dates[i]]=(r.known,targets(r)[method])
    return rules


def transfer(val, amounts, weights, scenario):
    rate=scenario.fee/10000
    tickets=np.array([2.,1.]) * (scenario.fee/15)
    net=val
    for _ in range(30):
        desired=weights*net
        delta=desired-amounts
        active=abs(delta)>val*1e-10
        fee=abs(delta[active]).sum()*rate+tickets[active].sum()
        if abs(val-fee-net)<1e-9:
            return desired,fee,delta
        net=val-fee
    raise ArithmeticError('commissioni non convergenti')


def simulate(nav, bench, schedule, case):
    dates=nav.index
    assert bench.index.equals(dates)
    risk=INITIAL/nav.iloc[0]; broad=0.; cash=0.
    state=FULL; desired_state=FULL; known=pd.NaT; records=[]
    marked=bench.ffill()
    for i,day in enumerate(dates):
        base=nav.iat[i]; quote=marked.iat[i]; traded_price=bench.iat[i]
        if not np.isfinite(quote):
            assert broad==0
            quote=1.
        amounts=np.array([risk*base,broad*quote]);v=cash+amounts.sum()
        w=b=np.nan;fee=dr=db=0.;post=v
        if day in schedule:
            known,desired_state=schedule[day]
        deferred=desired_state!=state and (desired_state[1]>0 or broad>0) and pd.isna(traded_price)
        if desired_state!=state and not deferred:
            assert known<day
            w,b=desired_state
            amounts,fee,delta=transfer(v,amounts,np.array([w,b]),case)
            post=v-fee
            dr,db=delta
            risk=amounts[0]/base;broad=amounts[1]/quote;cash=post-amounts.sum()
            assert min(cash,risk,broad)>-1e-7
            state=desired_state
        records.append(dict(date=day,u44=base,broad_open=quote,nav=v,post=post,cash=cash,
                u44_units=risk,benchmark_units=broad,target=w,target_benchmark=b,
                active_u44=state[0],active_benchmark=state[1],turn_u44=dr,turn_benchmark=db,
                fee=fee,known=known if np.isfinite(w) else pd.NaT,deferred=deferred))
    df=pd.DataFrame(records).set_index('date')
    # Budget verified from the next opening, independently of the trade solver.
    np.testing.assert_allclose(df.nav-df.fee,df.post,atol=2e-7)
    next_value=df.cash + df.u44_units*df.u44.shift(-1)+df.benchmark_units*df.broad_open.shift(-1)
    np.testing.assert_allclose(df.nav.iloc[1:],next_value.iloc[:-1],rtol=1e-12)
    return df


def inference(months):
    rng=np.random.default_rng(7544)
    draws=((rng.integers(0,82,size=(10000,14))[:,:,None]+np.arange(6))%82).reshape(10000,-1)[:,:82]
    q=months.copy()
    q['month']=q.start.dt.to_period('M')
    panel=q.pivot(index='month',columns=['market','method'],values='net')
    assert panel.shape==(82,len(METHODS)*3) and np.isfinite(panel).all().all()
    logs=np.log1p(panel.values);f=365.25/(COMPLETE-START).days
    growth=np.exp(logs.sum(axis=0)*f)
    boots=np.exp(logs[draws].sum(axis=1)*f)
    bounds=[]
    for ref in ('U44','U74'):
        deltas=[];samples=[];labels=[]
        for market in MARKETS:
            zero=panel.columns.get_loc((market,ref))
            for method in NEW:
                i=panel.columns.get_loc((market,method))
                deltas.append(growth[i]-growth[zero]);samples.append(boots[:,i]-boots[:,zero]);labels.append((market,method))
        samples=np.array(samples).T;deltas=np.array(deltas)
        scale=samples.std(axis=0,ddof=1);valid=scale>1e-10
        width=np.quantile(np.max(np.abs((samples[:,valid]-deltas[valid])/scale[valid]),axis=1),.95)
        for k,(market,method) in enumerate(labels):
            lo,hi=np.quantile(samples[:,k],[.025,.975])
            bounds.append(dict(market=market,method=method,ref=ref,delta_cagr=deltas[k],
                     marginal_lo=lo,marginal_hi=hi,simultaneous_lo=deltas[k]-width*scale[k],
                     simultaneous_hi=deltas[k]+width*scale[k]))
    write(pd.DataFrame(bounds),'INTERVALLI.csv')


def analyze():
    navs=curves()
    sig=read(HERE/'SEGNALI.csv',parse_dates=['date','known'])
    broad=read(HERE/'BENCHMARK.csv.gz',parse_dates=['date'])
    ref74=read(PROJECT/'u74/COPPIA_CONTI.csv.gz',parse_dates=['date'])
    reference=read(PROJECT/'u74/COPPIA_SINTESI.csv')
    all_stats=[];daily=[];monthly=[];decisions=[]
    mapping={'BASE':'BASE','DOPPIO':'COSTI_30','RITARDO':'RITARDO','STRESS':'STRESS'}
    for market in MARKETS:
        bench=broad[broad.market==market].set_index('date').open
        for case in CASES:
            nav=navs[market,case.fee]
            s=sig[(sig.market==market)&(sig.bps==case.fee)].sort_values('date')
            for method in METHODS:
                schedule=planned(s,nav.index,method,case.delay)
                b=simulate(nav,bench,schedule,case)
                if method=='U44':
                    np.testing.assert_allclose(b.nav,INITIAL*nav,rtol=2e-13)
                if method=='U74':
                    valid=reference[(reference.market==market)&(reference.case==mapping[case.name])&
                                    (reference.method=='COPPIA')&(reference.window=='INTERO')].iloc[0]
                    check=stats(b.nav)
                    np.testing.assert_allclose([check['cagr'],check['maxdd']],[valid.cagr,valid.maxdd],atol=1e-11)
                    if case.name=='BASE':
                        np.testing.assert_allclose(b.nav,ref74[ref74.market==market].pre,rtol=2e-12)
                if case.name=='BASE':
                    daily.append(b.reset_index().assign(market=market,method=method))
                    for r in s.itertuples():
                        w,idx=targets(r)[method]
                        decisions.append(dict(market=market,date=r.date,method=method,known=r.known,
                                              u44=w,benchmark=idx,cash=1-w-idx))
                    dates=s.date.to_list()
                    for left,right in zip(dates,dates[1:]):
                        change=b.nav.at[right]/b.nav.at[left]-1
                        monthly.append(dict(market=market,method=method,start=left,end=right,net=change))
                for window,left,right in [('INTERO',START,nav.index[-1]),('82_CICLI',START,COMPLETE),
                    ('PRE_LUGLIO',START,JULY),('RECENTE',JULY,nav.index[-1]),
                    ('2020_23',START,pd.Timestamp('2024-01-02')),('2024_GIU26',pd.Timestamp('2024-01-02'),JULY)]:
                    z=b.loc[left:right]
                    all_stats.append(dict(market=market,case=case.name,method=method,window=window,start=left,end=right,
                        **stats(z.nav),transitions=z.target.iloc[:-1].count(),fees=z.fee.iloc[:-1].sum(),
                        delayed_quotes=int(z.deferred.sum())))
    m=pd.DataFrame(monthly)
    write(pd.DataFrame(all_stats),'SINTESI.csv')
    for market,frame in pd.concat(daily).groupby('market'):
        write(frame,f'NAV_{market}.csv.gz')
    write(m,'MESI.csv');write(pd.DataFrame(decisions),'PIANI.csv')
    inference(m)


if __name__=='__main__':
    analyze()
