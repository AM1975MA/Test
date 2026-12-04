"""Mechanism check: preserve the published first ticker, its source cluster and cash months."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from panel import BM,PROJECT,LAST
from bars import metadata
from ledger94 import feed
from study import Plan,save

def derive(market,cache,inputs):
    op,cl=feed(market,cache,inputs)
    cash=metadata(market)
    plans=pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date']).query('market==@market')
    ranks=pd.concat([pd.read_csv(x,usecols=['date','ticker','eligible','rank','known','score_date'],
                      parse_dates=['date','known','score_date']) for x in sorted((PROJECT/'u76/results'/market).glob('CANDIDATI_[0-9][0-9][0-9][0-9].csv.gz'))])
    ranks['month']=ranks.date.dt.to_period('M')
    groups={d:g for d,g in ranks.groupby('month')}
    cluster=pd.read_csv(PROJECT/f'u87_selezione/results/CANDIDATI_{market}.csv.gz',usecols=['date','ticker','cluster'],parse_dates=['date'])
    snapshots={d:g.set_index('ticker').cluster for d,g in cluster.groupby('date')}
    source=cl.pct_change(252,fill_method=None).shift()
    out=[]
    for r in plans.itertuples():
        a,b=r.a,r.b
        if pd.notna(a) and r.origine_cluster=='U87':
            orig=snapshots[r.date]
            g=groups[r.date.to_period('M')]
            assert (g[['known','score_date']].max(axis=1)<r.date).all()
            assert orig[a]==r.cluster_a
            g=g[g.ticker.isin(cash.index)&g.eligible&g['rank'].notna()].copy()
            g['cluster']=g.ticker.map(orig)
            g['family']=g.ticker.map(cash.family)
            g=g[g.cluster.ge(0)].sort_values('rank').drop_duplicates('family').head(10)
            g=g[g.cluster.ne(r.cluster_a)&g.family.ne(cash.family[a])].copy()
            g['momentum']=g.ticker.map(source.loc[r.date])
            g=g.dropna(subset=['momentum']).sort_values(['momentum','rank'],ascending=[False,True])
            if len(g):
                b=g.iloc[0].ticker
                assert orig[b]!=orig[a]
        out.append(Plan(r.date,'U91_A_FISSO',a,.5,b,.5))
    save(pd.DataFrame(out).assign(market=market),cache/f'{market}_a_fisso.csv')

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('market',choices=BM);a.add_argument('cache',type=Path);a.add_argument('inputs',type=Path)
    p=a.parse_args();derive(p.market,p.cache,p.inputs)
