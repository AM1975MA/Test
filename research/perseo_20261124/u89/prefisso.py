"""Tronca le quotazioni: verifica previsioni emesse e date di maturazione."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from archivi_u89 import OUT,MARKETS,bars,ranks,save
from trasmissione import factors,fit,targets,weekly_close

def run(cache):
    cutoff=pd.Timestamp('2024-10-01')
    rank=ranks('USA'); ref=rank.loc[rank.date<=cutoff,'date'].max()
    _,us=bars(cache,'USA')
    weeks=weekly_close(us.loc[us.index<cutoff]); factors_us=factors(weeks,rank[rank.date.eq(ref)],cutoff)
    records=[]
    for raw in [False,True]:
        suffix='_RENDIMENTO' if raw else ''
        all_scores=pd.read_csv(OUT/f'PREVISIONI{suffix}.csv.gz',parse_dates=['date'])
        for market in MARKETS:
            op,cl=bars(cache,market)
            group=all_scores[all_scores.date.eq(cutoff)&all_scores.market.eq(market)]
            assert len(group)>0
            op=op.loc[op.index<cutoff];cl=cl.loc[cl.index<cutoff]
            y,end=targets(op,cl,weeks.index,normalize=not raw)
            v,_,latest=fit(factors_us,y,end,weeks.index,cutoff)
            ids=cl.columns.get_indexer(group.ticker);assert (ids>=0).all()
            err=np.max(abs(v[ids]-group.forecast.to_numpy()))
            assert err<1.e-9 and latest<cutoff
            records.append(dict(market=market,cutoff=cutoff,raw=raw,compared=len(ids),latest=latest,max_error=err))
    save(pd.DataFrame(records),'PREFISSO.csv')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);run(p.parse_args().cache)
