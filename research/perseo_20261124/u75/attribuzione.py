"""Conseguenza dell'esenzione locale e controllo combinatorio a parità di frequenza."""
from itertools import combinations
import numpy as np
import pandas as pd
from conti import targets
from dati import HERE, MARKETS, read, write
from studio import START, INITIAL


def permutations(signals, book, benchmark, expected):
    s=signals.reset_index(drop=True)
    enabled=np.flatnonzero(s['corr'].ge(.8))
    exempt=np.flatnonzero(s['corr'].ge(.8)&s.confirmed)
    combos=list(combinations(enabled,len(exempt)))
    scenarios=len(combos)
    risk_target=np.ones((scenarios,len(s)))
    raw=np.array([targets(r)['MERCATO'] for r in s.itertuples()])
    risk_target[:]=raw[:,0]
    for i,skip in enumerate(combos):
        if skip:
            risk_target[i,list(skip)]=1.
    idx_of_date={day:i for i,day in enumerate(s.date)}
    state=np.zeros(scenarios,dtype='int8')
    goal=state.copy();units=np.full(scenarios,INITIAL/book.iloc[0]);bench_units=np.zeros(scenarios)
    cash=np.zeros(scenarios)
    marks=benchmark.ffill()
    for i,(day,price) in enumerate(book.items()):
        if day in idx_of_date:
            j=idx_of_date[day]
            goal=np.where(risk_target[:,j]==1,0,2 if raw[j,1] else 1)
        if not (state!=goal).any():
            continue
        px=marks.iat[i]
        active=(state!=goal)&(~((state==2)|(goal==2))|np.isfinite(benchmark.iat[i]))
        if not active.any():
            continue
        bprice=px if np.isfinite(px) else 1.
        old1=units[active]*price;old2=bench_units[active]*bprice
        v=cash[active]+old1+old2
        w1=np.where(goal[active]==0,1.,.5);w2=np.where(goal[active]==2,.5,0.)
        net=v.copy()
        for _ in range(20):
            d1=abs(w1*net-old1);d2=abs(w2*net-old2)
            mask1=d1>v*1e-10;mask2=d2>v*1e-10
            updated=v-(.0015*(d1*mask1+d2*mask2)+2*mask1+mask2)
            if np.max(abs(updated-net))<1e-9:
                break
            net=updated
        state[active]=goal[active]
        units[active]=w1*net/price;bench_units[active]=w2*net/bprice
        cash[active]=net*(1-w1-w2)
    final=cash+units*book.iloc[-1]+bench_units*marks.iloc[-1]
    obs=combos.index(tuple(exempt))
    np.testing.assert_allclose(final[obs],expected,atol=2e-6,rtol=1e-12)
    factor=365.25/(book.index[-1]-START).days;cg=(final/INITIAL)**factor-1
    return dict(concentrations=len(enabled),waivers=len(exempt),assignments=scenarios,actual=cg[obs],
                median=np.median(cg),min=cg.min(),max=cg.max(),
                at_least_actual=(cg>=cg[obs]-1e-12).sum(),share_at_least_actual=(cg>=cg[obs]-1e-12).mean())


def main():
    s=read(HERE/'SEGNALI.csv',parse_dates=['date']).query('bps==15')
    bench=read(HERE/'BENCHMARK.csv.gz',parse_dates=['date'])
    output=[];changes=[]
    for market in MARKETS:
        signals=s[s.market==market].sort_values('date')
        daily=read(HERE/f'NAV_{market}.csv.gz',parse_dates=['date'])
        nav=daily.pivot(index='date',columns='method',values='nav')
        idx=bench[bench.market==market].set_index('date').open
        output.append(dict(market=market,**permutations(signals,nav.U44/INITIAL,idx,nav.CONFERMA.iloc[-1])))
        dates=signals.date.to_list()
        for i,row in enumerate(signals.itertuples()):
            end=dates[i+1] if i+1<len(dates) else nav.index[-1]
            if row.corr>=.8:
                r=nav.loc[end]/nav.loc[row.date]-1
                changes.append(dict(market=market,date=row.date,end=end,exempt=row.confirmed,
                      a=row.a,b=row.b,corr=row.corr,local_a=row.local_a,local_b=row.local_b,
                      U44=r.U44,U74=r.U74,MERCATO=r.MERCATO,CONFERMA=r.CONFERMA,
                      delta_vs_mercato=r.CONFERMA-r.MERCATO))
    write(pd.DataFrame(output),'PLACEBO_CONFERMA.csv')
    write(pd.DataFrame(changes),'EPISODI_CONCENTRAZIONE.csv')


if __name__=='__main__':
    main()
