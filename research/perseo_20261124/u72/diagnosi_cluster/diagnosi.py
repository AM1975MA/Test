"""Diagnosi sui primi 100 congelati U72, senza addestrare un ulteriore modello."""
import argparse
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from studio72 import OUT,standard_market,trade_republic,features,ranks


def diagnose(m):
    pairbook=pd.read_csv(OUT/f'FINALE_{m.label}.csv.gz').set_index(['date','lag'])
    orderbook=np.load(OUT/f'RANK_FINALE_{m.label}.npz')
    first=np.load(OUT/f'RANK_PRIMI_{m.label}.npz')
    stamps=list(orderbook['dates']);rows=[]
    for month in m.months:
        day=m.dates[month.entry];stamp=str(day.date())
        if stamp not in stamps:
            continue
        t=stamps.index(stamp);rank=orderbook['FINALE100'][t]
        short=(rank>0)&(rank<=100)&(month.groups>=0)
        assert np.array_equal(short,(first['PRIMI_DUE'][t]>0)&(first['PRIMI_DUE'][t]<=100)&(month.groups>=0))
        for label_scope,mask in [('primi100',short),('intera', (rank>0)&(month.groups>=0))]:
            scope=np.flatnonzero(mask)
            scope=scope[np.argsort(rank[scope])];groups=month.groups[scope];gids=np.unique(groups)
            pool,_,_=features(m,month,month.entry-1)
            for lag in (0,1):
                r=pairbook.loc[stamp,lag]
                lookup=dict(zip(m.names[month.reps[scope]],scope,strict=True))
                pair=np.array([lookup[r.a],lookup[r.b]])
                g=month.groups[pair]
                assert len(set(g))==2
                gross=np.log(m.execution[month.end+lag,month.reps[pool]]/m.execution[month.entry+lag,month.reps[pool]])
                obs=np.isfinite(gross);absrank=np.full(len(rank),np.nan);fut=np.full(len(rank),np.nan)
                fut[pool]=ranks(gross);absrank[pool[obs]]=rankdata(-gross[obs],method='min')
                members=[scope[groups==label] for label in gids]
                leaders=np.array([v[0] for v in members])
                np.testing.assert_array_equal(pair,leaders[np.searchsorted(gids,g)])
                for name,hit in [('primi2',absrank<=2),('quartile',fut>=.75)]:
                    hit_actual=int(hit[pair].sum())
                    assert hit_actual==(r.strict2 if name=='primi2' else r.hit)
                    for opt,win in [(0,hit),(1,hit|~np.isfinite(fut))]:
                        rates=np.array([win[v].mean() for v in members])
                        has=np.array([win[v].any() for v in members]);sel=np.searchsorted(gids,g)
                        correct_stock=int(has[sel].sum());correct_group=min(2,int(win[leaders].sum()))
                        either=min(2,int(has.sum()));actual=int(win[pair].sum())
                        assert actual<=min(correct_stock,correct_group)<=max(correct_stock,correct_group)<=either
                        rows.append(dict(market=m.label,date=stamp,lag=lag,objective=name,optimistic=opt,
                                         scope=label_scope,eligible=len(scope),groups=len(gids),selected_group_members=len(members[sel[0]])+len(members[sel[1]]),
                                         actual=actual,perfect_ticker=correct_stock,perfect_group=correct_group,both_perfect=either,
                                         random_member_in_selected_groups=rates[sel].sum(),random_member_in_random_groups=2*rates.mean()))
    return rows


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',type=Path,required=True);cli.add_argument('--tr-prezzi',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    a=cli.parse_args();rows=[]
    for name in ('USA','EU','TR'):
        print(name,flush=True)
        rows+=diagnose(trade_republic(a.tr_prezzi) if name=='TR' else standard_market(name,a.inputs))
    a.out.mkdir(exist_ok=True,parents=True)
    df=pd.DataFrame(rows)
    df.to_csv(a.out/'MESI.csv.gz',index=False,float_format='%.10g',compression={'method':'gzip','mtime':0})
    totals=[]
    for (name,lag,obj,opt,scope),g in df.groupby(['market','lag','objective','optimistic','scope']):
        assert len(g)==82
        for period,d in [('TUTTO',g),('2020-23',g[g.date<'2024']),('2024-26',g[g.date>='2024'])]:
            totals.append(dict(market=name,lag=lag,objective=obj,optimistic=opt,scope=scope,period=period,slots=2*len(d),
                **d[['actual','perfect_ticker','perfect_group','both_perfect','random_member_in_selected_groups','random_member_in_random_groups']].sum(),
                mean_groups=d.groups.mean(),mean_selected_size=d.selected_group_members.mean()/2))
    pd.DataFrame(totals).to_csv(a.out/'SINTESI.csv',index=False,float_format='%.10g')
