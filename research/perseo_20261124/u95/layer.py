"""Hold Perseo's first leg fixed and rerank its ten historical families for the second."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from evaluate import METHODS, VERIFY, simulate, summary, reference, interval, save, Plan
from trajectories import HERE, FIRST, LAST, CUT
from opportunity import archived
from bars import metadata


def plans(market,cache,work,short):
    tag='_prefix' if short else ''
    forecast=pd.concat([pd.read_pickle(work/(market+tag+'_'+kind+'.pkl'))[
        ['date','method','ticker','family','cluster','score']] for kind in ['forecast','ridge']])
    ranked={day:g for day,g in forecast.groupby('date')}
    roster=pd.read_pickle(cache/(market+tag+'.pkl')).set_index(['date','ticker'])
    archive=archived(market,metadata(market))
    rows=[]
    for day,base in reference(market)['U94'].fillna('').iterrows():
        if short and day>CUT:
            continue
        def add(method,ticker,n):
            rows.append(dict(date=day,method=method,a=base.a,wa=.5 if base.a else 0,b=ticker,
                             wb=.5 if ticker else 0,changed=ticker!=base.b,candidates=n))
        add('U94',base.b,0)
        pool=pd.DataFrame()
        if day in ranked and base.a and day.to_period('M') in archive:
            top=archive[day.to_period('M')].head(10)
            assert (top[['known','score_date']].max(axis=1)<day).all()
            first=roster.loc[(day,base.a)]
            g=ranked[day]
            pool=g[(g.cluster!=first.cluster)&(g.family!=first.family)&g.family.isin(top.family)]
        for method in METHODS:
            candidates=pool[pool.method==method] if len(pool) else pool
            # At least two options are needed for a real choice between candidates.
            b=base.b if len(candidates)<2 else candidates.sort_values(['score','ticker'],ascending=[False,True]).ticker.iloc[0]
            add(method,b,len(candidates))
    return pd.DataFrame(rows)


def run(market,cache,work,out):
    d=plans(market,cache,work,False)
    prefix=plans(market,cache,work,True)
    pd.testing.assert_frame_equal(d[d.date<=CUT].reset_index(drop=True),prefix)
    with np.load(cache/(market+'.npz')) as bars:
        di,syms=pd.DatetimeIndex(bars['dates']),pd.Index(bars['names'])
        opening=pd.DataFrame(bars['open'],index=di,columns=syms)
        close=pd.DataFrame(bars['close'],index=di,columns=syms)
    stats=[]
    normal={}
    for method,g in d.groupby('method'):
        entries=[Plan(*r) for r in g[list(Plan._fields)].itertuples(index=False,name=None)]
        for bps,lag in [(15,0),(30,0),(15,1),(30,1)]:
            nav,orders,_=simulate(opening,close,entries,FIRST,LAST,bps,lag,record=True)
            if (bps,lag)==(15,0):
                normal[method]=nav
            for phase,start in [('completo',FIRST),('verifica',VERIFY)]:
                period=g[(g.date>=start)&(g.date<LAST)]
                stats.append(dict(method=method,phase=phase,bps=bps,lag=lag,market=market,
                                  changed=period.changed.sum(),cycles=len(period),**summary(nav.loc[start:],orders)))
    diffs=[]
    dates=d[d.method=='U94'].date
    for phase,start in [('completo',FIRST),('verifica',VERIFY)]:
        ret=pd.DataFrame(normal).loc[dates[dates>=start]].pct_change().dropna()
        for a,b in [('FORMA','U94'),('FORMA','STATO'),('RIDGE_FORMA','U94'),('RIDGE_FORMA','RIDGE_STATO'),
                    ('FORMA_ATR','FORMA'),('RIDGE_ATR','RIDGE_FORMA'),('INVERSA','U94'),('RIDGE_INVERSA','U94')]:
            delta=ret[a]-ret[b]
            lo,hi=interval(delta)
            diffs.append(dict(phase=phase,market=market,a=a,b=b,n=len(delta),mean=delta.mean(),lower=lo,upper=hi))
    save(pd.DataFrame(stats),out/('layer_conti_'+market+'.csv.gz'))
    save(d.assign(market=market),out/('layer_decisioni_'+market+'.csv.gz'))
    save(pd.DataFrame(diffs),out/('layer_delta_'+market+'.csv'))


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('market')
    args.add_argument('cache',type=Path)
    args.add_argument('work',type=Path)
    args.add_argument('--out',type=Path,default=HERE/'results')
    opt=args.parse_args()
    run(opt.market,opt.cache,opt.work,opt.out)
