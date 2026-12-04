"""Fixed second-leg ablations inside the historical shortlist and a trend control."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from panel import BM,OUT
from bars import metadata
from opportunity import archived
from ledger94 import feed,simulate,summary
from study import CASES,FIRST,LAST,CUT,DEVEND,Plan,pick,save


def targets(data,archive,until):
    rows=[]
    for day,frame in data[(data.date>=FIRST)&(data.date<=until)].groupby('date'):
        g=frame[['ticker','family','cluster','mom252','market_on']].copy()
        a,b=pick(g,'mom252')
        w=.5 if g.market_on.iloc[0] else .25
        rows.append(Plan(day,'MOM252_MEZZA_TREND',a,w,b,w))
        old=archive.get(day.to_period('M'),pd.DataFrame(columns=['family','rank']))
        if len(old):
            assert (old[['known','score_date']].max(axis=1)<day).all()
        ranked=g.merge(old.head(10)[['rank','family']],on='family').sort_values('rank')
        for rule in ['ROSA_RANGO','ROSA_SECONDA','ROSA_ENTRAMBE']:
            by_mom=lambda f:f.sort_values(['mom252','rank'],ascending=[False,True],na_position='last')
            first=by_mom(ranked) if rule=='ROSA_ENTRAMBE' else ranked
            a=b=''
            if len(first):
                x=first.iloc[0];a=x.ticker
                rem=first[first.cluster.ne(x.cluster)&first.family.ne(x.family)]
                if len(rem):
                    b=(rem if rule=='ROSA_RANGO' else by_mom(rem)).iloc[0].ticker
            rows.append(Plan(day,rule,a,.5,b,.5))
    return rows


def run(market,cache,inputs):
    op,cl=feed(market,cache,inputs)
    old=archived(market,metadata(market))
    data=pd.read_pickle(cache/(market+'.pkl'))
    plans=targets(data,old,LAST)
    cutoff=pd.Timestamp('2024-06-14')
    assert [r for r in plans if r.date<=cutoff]==targets(pd.read_pickle(cache/(market+'_prefix.pkl')),old,cutoff)
    stats=[];navs=[];logs=[]
    for rule in sorted(set(r.method for r in plans)):
        for bps,lag in CASES:
            nav,orders,blocked=simulate(op,cl,[r for r in plans if r.method==rule],FIRST,LAST,bps,lag,record=True)
            tags=dict(method=rule,market=market,bps=bps,lag=lag)
            navs.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags))
            if (bps,lag)==(15,0):
                logs.append(orders.assign(**tags))
            for phase,series in [('full',nav),('dev',nav.loc[:DEVEND]),('confirm',nav.loc[CUT:])]:
                stats.append(dict(**tags,phase=phase,blocked_run=blocked,**summary(series,orders)))
    for key,table in [('conti',pd.DataFrame(stats)),('nav',pd.concat(navs)),('ordini',pd.concat(logs)),
                      ('decisioni',pd.DataFrame(plans).assign(market=market))]:
        save(table,cache/f'{market}_rosa_{key}.csv.gz')


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('market',choices=BM);a.add_argument('cache',type=Path);a.add_argument('inputs',type=Path)
    p=a.parse_args();run(p.market,p.cache,p.inputs)
