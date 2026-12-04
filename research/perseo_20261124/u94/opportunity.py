"""Attainable ex-post opportunity, availability of old scores, and matched random pairs."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from panel import PROJECT,OUT,BM
from bars import metadata
from ledger94 import feed,simulate,summary
from study import FIRST,LAST,CUT,Plan,pick,save


def archived(market,cat):
    folder=PROJECT/'u76/results'/market
    rows=pd.concat([pd.read_csv(x,usecols=['date','ticker','eligible','rank','score','known','score_date'],
                                parse_dates=['date','known','score_date']) for x in sorted(folder.glob('CANDIDATI_[0-9][0-9][0-9][0-9].csv.gz'))])
    valid=rows[rows.eligible & rows['rank'].notna() & rows.ticker.isin(cat.index)].copy()
    valid['family']=valid.ticker.map(cat.family)
    valid['month']=valid.date.dt.to_period('M')
    valid=valid.sort_values('rank').drop_duplicates(['month','family'])
    return {m:g for m,g in valid.groupby('month')}


def diagnose(market,cache,inputs,randoms):
    data=pd.read_pickle(cache/(market+'.pkl'))
    cat=metadata(market)
    old=archived(market,cat)
    op,close=feed(market,cache,inputs)
    pairs=pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date']).query('market==@market').set_index('date')
    rng=np.random.default_rng(9404)
    rows=[];sample={key:[[] for _ in range(randoms)] for key in ['tutti','classificati']}
    for day,g in data[(data.date>=FIRST)&(data.end<=LAST)].groupby('date'):
        end=g.end.iloc[0]
        ranked=old.get(day.to_period('M'),pd.DataFrame(columns=['family','rank']))
        assert not len(ranked) or (ranked[['known','score_date']].max(axis=1)<day).all()
        in_old=g[g.family.isin(ranked.family)]
        top=g[g.family.isin(ranked.head(10).family)]
        leg=pairs.loc[day]
        selected=[t for t in (leg.a,leg.b) if pd.notna(t)]
        real=(op.loc[end,selected]/op.loc[day,selected]-1).mean() if selected else 0.
        rec=dict(market=market,date=day,end=end,families=len(g),observed=g.ret.notna().sum(),
                 ranked=len(in_old),top10_size=len(top),winning_family_ranked=g.loc[g.ret.idxmax(),'family'] in set(ranked.family),
                 winning_family_top10=g.loc[g.ret.idxmax(),'family'] in set(ranked.head(10).family),
                 prior_pick_gross=real,benchmark=g.bm_ret.iloc[0],median=g.ret.median(),
                 p90=g.ret.quantile(.9),p10=g.ret.quantile(.1),had_pair=len(selected)==2)
        for key,pool in [('tutti',g),('classificati',in_old),('top10',top)]:
            p=pool.dropna(subset=['ret']).sort_values('ret',ascending=False).drop_duplicates('cluster').head(2)
            rec['oracle_'+key]=p.ret.mean() if len(p)==2 else np.nan
            if key=='top10' or randoms==0:
                continue
            tickers=pool.ticker.to_numpy()
            labels=pool.cluster.to_numpy()
            # Draw independent pairs without conditioning on entry/exit prices.
            # Rejection sampling is uniform across ordered pairs with distinct clusters.
            for j in range(randoms):
                a=b=''
                if len(selected)==2 and len(np.unique(labels))>=2:
                    while True:
                        ii,jj=rng.integers(len(labels),size=2)
                        if labels[ii]!=labels[jj]:
                            a,b=tickers[ii],tickers[jj]
                            break
                sample[key][j].append(Plan(day,key,a,.5,b,.5))
        rows.append(rec)
    stats=[]
    for key,paths in sample.items():
        for i,path in enumerate(paths):
            nav,orders,_=simulate(op,close,path,FIRST,LAST,15,0)
            for phase,series in [('full',nav),('confirm',nav.loc[CUT:])]:
                stats.append(dict(pool=key,path=i,phase=phase,**summary(series,orders)))
    save(pd.DataFrame(rows),cache/f'{market}_opportunita.csv')
    if stats:
        save(pd.DataFrame(stats),OUT/'coppie_casuali_eu.csv.gz')


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('market',choices=BM);a.add_argument('cache',type=Path);a.add_argument('inputs',type=Path)
    a.add_argument('--random',type=int,default=0)
    p=a.parse_args();diagnose(p.market,p.cache,p.inputs,p.random)
