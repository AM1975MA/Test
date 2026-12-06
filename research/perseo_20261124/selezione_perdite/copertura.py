"""Diagnosi retrospettiva della copertura dei vincitori da parte del generatore SETTORI."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from episodi import market, save


def run(previous,out):
    summaries=[];details=[]
    for name in market.MARKETS:
        f=pd.read_csv(previous/f'previsioni_settori_{name}.csv.gz',parse_dates=['date','end'])
        c=pd.read_csv(previous/f'cambi_settori_{name}.csv.gz',parse_dates=['date']).query("method=='SETTORI' and final!=old")
        groups={day:g.dropna(subset=['ret']).set_index('ticker') for day,g in f.groupby('date')}
        for r in c.itertuples():
            u=groups.get(r.date)
            if u is None or len(u)<10 or r.final not in u.index or r.old not in u.index:continue
            u=u.copy()
            cuts=int(np.ceil(.10*len(u)))
            threshold=u.ret.nlargest(cuts).iloc[-1]
            decile=u.ret>=threshold
            substitutes=u.index!=r.old
            rank=u.ret.rank(pct=True,method='average')
            details.append(dict(market=name,date=r.date,end=u.end.iloc[0],n=len(u),top_count=decile.sum(),
                                old=r.old,new=r.final,old_win=decile.at[r.old],new_win=decile.at[r.final],
                                chance=decile[substitutes].mean(),new_percentile=rank.at[r.final],
                                old_percentile=rank.at[r.old],spread=u.ret.at[r.final]-u.ret.at[r.old],
                                cutoff_minus_new=threshold-u.ret.at[r.final]))
    d=pd.DataFrame(details)
    for m,g in d.groupby('market'):
        summaries.append(dict(market=m,comparable_plans=len(g),mean_families=g.n.mean(),candidate_top=g.new_win.sum(),
                              incumbent_top=g.old_win.sum(),expected_if_random=g.chance.sum(),
                              median_candidate_pct=g.new_percentile.median(),median_held_pct=g.old_percentile.median(),
                              median_gap_to_top_decile=g.cutoff_minus_new.median()))
    # Common calendar blocks retain contemporaneous dependence between the markets.
    grid=pd.period_range('2020-01','2026-10',freq='M')
    rng=np.random.default_rng(20261206)
    starts=rng.integers(len(grid),size=(12000,(len(grid)+5)//6))
    idx=((starts[:,:,None]+np.arange(6))%len(grid)).reshape(len(starts),-1)[:,:len(grid)]
    comparisons=[]
    for label,sub in [('TUTTI',d),('USA_EU',d[d.market!='TR']),*list(d.groupby('market'))]:
        g=sub.assign(diff=sub.new_win.astype(int)-sub.old_win.astype(int))
        month=g.groupby(g.date.dt.to_period('M')).agg(diff=('diff','sum'),n=('diff','size')).reindex(grid,fill_value=0)
        assert month.n.sum()==len(sub)
        totals=month.n.to_numpy()[idx].sum(axis=1)
        valid=totals>0
        ratio=month['diff'].to_numpy()[idx].sum(axis=1)[valid]/totals[valid]
        lo,hi=np.quantile(ratio,[.025,.975])
        no25=g[g.date.dt.year!=2025]
        comparisons.append(dict(market=label,plans=len(g),candidate_hits=g.new_win.sum(),held_hits=g.old_win.sum(),
                                both=(g.new_win & g.old_win).sum(),random_expectation=g.chance.sum(),
                                diff=g['diff'].mean(),low=lo,high=hi,without2025=no25['diff'].mean()))
    save(pd.DataFrame(comparisons),out/'confronto_decile.csv')
    save(d,out/'copertura_vincitori_dettaglio.csv')
    save(pd.DataFrame(summaries),out/'copertura_vincitori.csv')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('previous',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    run(a.previous,a.out)
