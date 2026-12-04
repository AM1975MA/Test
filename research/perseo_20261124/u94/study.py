"""Generate dated decisions without future labels, then execute all panels identically."""
from pathlib import Path
import argparse
from zipfile import ZipFile
from collections import namedtuple
import numpy as np
import pandas as pd
from panel import BM,OUT,PROJECT,LAST,SAFE
from bars import INPUT,metadata
from ledger94 import feed,simulate,summary

Plan=namedtuple('Plan','date method a wa b wb')
FIRST=pd.Timestamp('2020-01-02')
CUT=pd.Timestamp('2024-01-02')
DEVEND=pd.Timestamp('2023-12-01')
CASES=[(15,0),(30,0),(15,1),(30,1)]


def save(x,path):
    x.to_csv(path,index=False,float_format='%.12g',compression={'method':'gzip','mtime':0} if path.suffix=='.gz' else None)


def v2_scores(inputs):
    with ZipFile(next(inputs.rglob(INPUT['base'][0]))) as z:
        path,=[n for n in z.namelist() if n.endswith('/EU165_NATIVE_MODEL_SCORES_AND_LABELS.csv.gz')]
        d=pd.read_csv(z.open(path),compression='gzip',usecols=['signal_date','ticker','model','score'],
                      parse_dates=['signal_date'])
    return d[d.model.eq('V2_FULL_HYBRID')].set_index(['signal_date','ticker']).score.unstack()


def pick(g,score):
    rank=g.dropna(subset=[score]).sort_values([score,'ticker'],ascending=[False,True])
    if rank.empty:
        return '', ''
    a=rank.iloc[0];other=rank[(rank.cluster!=a.cluster)&(rank.family!=a.family)]
    return (a.ticker,other.iloc[0].ticker) if len(other) else (a.ticker,'')


def signals(market,data,native=None):
    cat=metadata(market)
    bm=BM[market];family=cat.family[bm]
    new=[]
    for day,g in data.groupby('date'):
        # The selection interface receives only information known at the preceding close.
        g=g[SAFE].copy()
        on=bool(g.market_on.iloc[0])
        def add(method,a='',wa=0.,b='',wb=0.):
            new.append(Plan(day,method,a,wa if a else 0.,b,wb if b else 0.))
        add('INDICE',bm,1)
        add('INDICE_TREND',bm if on else '',1)
        for key,score in [('MOM252','mom252'),('RESIDUO','resid6'),('TOP2_ML','forecast')]:
            a,b=pick(g,score)
            add(key,a,.5,b,.5)
        distinct=g[(g.cluster!=g.bm_cluster)&(g.family!=family)]
        lead,_=pick(distinct,'forecast')
        positive=distinct[distinct.positive]
        cand,_=pick(positive,'forecast')
        value=g.set_index('ticker').forecast.get(cand,np.nan)
        sat=cand if value>.003 else ''
        add('NUCLEO_ML',bm if on else '',.5,sat,.5)
        add('SENZA_TREND_INDICE',bm,.5,sat,.5)
        add('SENZA_SOGLIE_SATELLITE',bm if on else '',.5,lead,.5)
        a,_=pick(positive,'resid6')
        if a and positive.set_index('ticker').resid6[a]<=0:
            a=''
        add('NUCLEO_RESIDUO',bm if on else '',.5,a,.5)
        if native is not None:
            rows=native[(native.index<day)&(native.index.to_period('M')==day.to_period('M')-1)]
            if len(rows):
                g['v2']=g.ticker.map(rows.iloc[-1])
                a,b=pick(g,'v2')
                add('ETF_TRADER_V2',a,.5,b,.5)
    return new


def source_plans(market):
    current=pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date']).query('market==@market')
    def target(row,method):
        return Plan(row.date,method,row.a if pd.notna(row.a) else '',.5,row.b if pd.notna(row.b) else '',.5)
    paths=[target(r,'U91_MENSILE') for r in current.itertuples()]
    if market=='EU':
        cat=metadata(market)
        d=pd.read_csv(PROJECT/'u90/risultati/SEGNALI_EU.csv',parse_dates=['date'])
        for r in d.itertuples():
            row=target(r,'U90_VECCHIE_COPPIE')
            paths.append(row)
            legs=[(s if s in cat.index else (BM[market] if s else '')) for s in [row.a,row.b]]
            paths.append(Plan(row.date,'U90_SOSTITUISCI_ESCLUSI_CON_INDICE',legs[0],.5,legs[1],.5))
    return paths


def run(market,cache,inputs):
    panel=pd.read_pickle(cache/(market+'.pkl'))
    prefix=pd.read_pickle(cache/(market+'_prefix.pkl'))
    keys=['date','ticker']
    past=panel[panel.date<=prefix.date.max()].sort_values(keys)
    short=prefix.sort_values(keys)
    cols=[x for x in panel if x not in ('end','ret','bm_ret')]
    pd.testing.assert_frame_equal(past[cols],short[cols],atol=2e-12,rtol=0)
    native=v2_scores(inputs) if market=='EU' else None
    plans=signals(market,panel,native)
    assert [r for r in plans if r.date<=prefix.date.max()]==signals(market,prefix,native)
    plans+=source_plans(market)
    decisions=pd.DataFrame(plans).sort_values(['method','date'])
    opening,closing=feed(market,cache,inputs)
    navs=[];orders=[];stats=[];months=[]
    new=set(panel.date)
    rotations=sorted(x for x in new if FIRST<=x<=LAST)
    assert len(rotations)==83,(market,len(rotations))
    for method,g in decisions.groupby('method'):
        actual=list(g.itertuples(index=False))
        samples=[('main',FIRST,LAST)]
        if market!='TR' and g.date.min()<pd.Timestamp('2014-01-01'):
            start=g.loc[g.date>=pd.Timestamp('2014-01-01'),'date'].min()
            samples.append(('early',start,FIRST))
        for mode,start,end in samples:
            if method=='ETF_TRADER_V2':
                ix=rotations.index(g.date.max())
                end=rotations[ix+1]
            if method.startswith('U90_') and market!='EU':
                continue
            if g.date.min()>start or start>=end:
                continue
            for bps,lag in CASES:
                nav,journal,blocked=simulate(opening,closing,actual,start,end,bps,lag,record=(bps,lag)==(15,0))
                tags=dict(market=market,method=method,bps=bps,lag=lag)
                if (bps,lag)==(15,0):
                    orders.append(journal.assign(**tags,sample=mode))
                navs.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags,sample=mode))
                spans={'early':nav} if mode=='early' else {'full':nav,'dev':nav.loc[:DEVEND],'confirm':nav.loc[CUT:]}
                for phase,series in spans.items():
                    base_dates=[d for d in new if series.index[0]<=d<=series.index[-1]]
                    stats.append(dict(**tags,phase=phase,months=len(base_dates)-1,blocked_run=blocked,**summary(series,journal)))
                month=nav.loc[sorted(d for d in new if start<=d<=end)]
                months.append(pd.DataFrame(dict(date=month.index[:-1],end=month.index[1:],net=month.values[1:]/month.values[:-1]-1)).assign(**tags,sample=mode))
    for name,table in [('decisioni',decisions.assign(market=market)),('conti',pd.DataFrame(stats)),('nav',pd.concat(navs)),
                        ('ordini',pd.concat(orders)),('mensili',pd.concat(months))]:
        save(table,cache/f'{market}_{name}.csv.gz')


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('market',choices=BM);a.add_argument('cache',type=Path);a.add_argument('inputs',type=Path)
    opt=a.parse_args()
    run(opt.market,opt.cache,opt.inputs)
