"""Translate the retrospective equal-endpoint finding into executable second-leg changes."""
import argparse
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
from evaluate import save, interval, VERIFY, simulate, summary, Plan, reference
from trajectories import BM, CUT, FIRST, LAST, HERE, build
from opportunity import archived
from bars import metadata


def decisions(market,cache,cutoff):
    panel=build(market,cache,cutoff)
    data=panel.data.copy()
    data['retrace']=1-panel.prices[:,-1]/panel.prices.max(axis=1)
    groups={d:g.set_index('ticker',drop=False) for d,g in data.groupby('date')}
    source='U94' if market=='EU' else 'U91'
    top=archived(market,metadata(market))
    plans=[]
    for day,base in reference(market)[source].fillna('').iterrows():
        if day>cutoff:
            continue
        def add(method,b):
            plans.append(dict(date=day,method=method,a=base.a,wa=.5 if base.a else 0,b=b,wb=.5 if b else 0,
                              prior_b=base.b,changed=b!=base.b,reference=source))
        add('BASE',base.b)
        candidates=pd.DataFrame()
        g=groups.get(day)
        if g is not None and base.a in g.index and base.b in g.index:
            a,b=g.loc[base.a],g.loc[base.b]
            ratio=g.vol63/b.vol63
            keep=(g.family!=a.family)&(g.family!=b.family)&(g.cluster!=a.cluster)&(abs(g.return63-b.return63)<=.01)
            keep &= ratio.between(1/1.1,1.1)&(g.retrace<=b.retrace-.03)
            candidates=g.loc[keep].reset_index(drop=True).copy()
            candidates['gap']=abs(candidates.return63-b.return63)
            candidates=candidates.sort_values(['retrace','gap','ticker'])
        for method in ['PANIERE','ROSA']:
            pool=candidates
            if len(pool) and method=='ROSA':
                old=top.get(day.to_period('M'),pd.DataFrame(columns=['family','known','score_date'])).head(10)
                assert not len(old) or (old[['known','score_date']].max(axis=1)<day).all()
                pool=pool[pool.family.isin(old.family)]
            add(method,pool.ticker.iloc[0] if len(pool) else base.b)
    return pd.DataFrame(plans)


def run(market,cache,out):
    d=decisions(market,cache,LAST)
    prefix=decisions(market,cache,CUT)
    pd.testing.assert_frame_equal(prefix,d[d.date<=CUT].reset_index(drop=True))
    with np.load(cache/(market+'.npz')) as bars:
        di,syms=pd.DatetimeIndex(bars['dates']),pd.Index(bars['names'])
        opening=pd.DataFrame(bars['open'],index=di,columns=syms)
        close=pd.DataFrame(bars['close'],index=di,columns=syms)
    stats=[]
    for bps,lag in [(15,0),(30,0),(15,1),(30,1)]:
        navs={}
        executed={}
        for method,g in d.groupby('method'):
            entries=[Plan(*r) for r in g[list(Plan._fields)].itertuples(index=False,name=None)]
            navs[method],executed[method],_=simulate(opening,close,entries,FIRST,LAST,bps,lag,record=True)
        for phase,start in [('completo',FIRST),('verifica',VERIFY)]:
            sampled=d[(d.method=='BASE')&(d.date>=start)].date
            ret=pd.DataFrame(navs).loc[sampled].pct_change().dropna()
            for method,nav in navs.items():
                delta=ret[method]-ret.BASE
                lo,hi=interval(delta)
                changed=d[(d.method==method)&d.date.between(start,LAST,inclusive='left')].changed.sum()
                stats.append(dict(phase=phase,market=market,method=method,bps=bps,lag=lag,changed=changed,
                                  cycles=len(delta),paired_mean=delta.mean(),lower=lo,upper=hi,
                                  **summary(nav.loc[start:],executed[method])))
    save(pd.DataFrame(stats),out/('sostituzioni_conti_'+market+'.csv'))
    save(d.assign(market=market),out/('sostituzioni_scelte_'+market+'.csv.gz'))


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('market',choices=BM)
    args.add_argument('cache',type=Path)
    args.add_argument('--out',type=Path,default=HERE/'results')
    opt=args.parse_args()
    with warnings.catch_warnings(),np.errstate(all='ignore'):
        warnings.simplefilter('ignore',RuntimeWarning)
        run(opt.market,opt.cache,opt.out)
