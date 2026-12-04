"""Paired ranking scores, interval diagnostics, executable monthly accounts, prefix replay."""
from pathlib import Path
import argparse
import sys
import warnings

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from functional import METHODS as RIDGE
from trajectories import METHODS as ANALOG, HORIZONS, FIRST, LAST, CUT, HERE

sys.path.insert(0,str(HERE.parent/'u94'))
from ledger94 import simulate, summary
from study import Plan, save

METHODS = ANALOG + RIDGE
VERIFY = pd.Timestamp('2024-01-02')
REFS = {'U94':'ROSA_SECONDA','U91':'U91_MENSILE'}


def export_scores(predictions,market,out):
    # Publish every upstream rank, including families which never entered a portfolio.
    keys=['date','ticker','family','cluster']
    ranks=predictions.pivot(index=keys,columns='method',values='score').reset_index()
    for year,group in ranks.groupby(ranks.date.dt.year):
        group.to_csv(out/f'punteggi_{market}_{year}.csv.gz',index=False,float_format='%.7f',
                     compression={'method':'gzip','mtime':0})
    date=predictions.date.max()
    recent=predictions.loc[predictions.date==date].drop(columns=['rank_actual']+[f'y{h}' for h in HORIZONS])
    save(recent,out/('previsioni_ultima_data_'+market+'.csv.gz'))


def reference(market):
    d = pd.read_csv(HERE.parent/'u94/results/decisioni.csv.gz',parse_dates=['date'])
    return {key:d[(d.market==market)&(d.method==name)&d.date.between(FIRST,LAST)].set_index('date')
            for key,name in REFS.items()}


def select(f):
    first = f.iloc[0]
    other = f[(f.cluster!=first.cluster)&(f.family!=first.family)]
    return pd.concat([f.iloc[:1],other.iloc[:1]])


def evaluate(market,cache,work,out):
    def combined(tag):
        return pd.concat([pd.read_pickle(work/(market+tag+'_'+kind+'.pkl')) for kind in ['forecast','ridge']],ignore_index=True)
    predictions = combined('')
    export_scores(predictions,market,out)
    prefix = combined('_prefix')
    cols = ['date','method','ticker','cluster','n_months','score'] + [s for s in predictions if s.startswith(('q','rank_')) and s!='rank_actual']
    subset = predictions[predictions.date<=CUT][cols].reset_index(drop=True)
    pd.testing.assert_frame_equal(subset,prefix[cols].reset_index(drop=True),check_exact=True)
    refs = reference(market)
    picks, forecasts, metrics, bands = [], [], [], []
    for (date,method),frame in predictions.groupby(['date','method'],sort=True):
        f = frame.sort_values(['score','ticker'],ascending=[False,True])
        pair = select(f)
        first = pair.iloc[0].ticker
        second = pair.iloc[1].ticker if len(pair)>1 else ''
        picks.append(dict(date=date,method=method,a=first,b=second,fallback=False))
        forecasts.append(pair)
        valid = f.dropna(subset=['rank_actual'])
        pair_ok = pair.dropna(subset=['rank_actual'])
        if len(valid)>=8 and len(pair_ok):
            metrics.append(dict(date=date,method=method,n=len(valid),picked=len(pair_ok),
                ic=spearmanr(valid.score,valid.rank_actual).statistic,
                quarter=(pair_ok.rank_actual>.75).sum(),winner=(pair_ok.rank_actual==1.).any(),
                top2=(pair_ok.rank_actual>1-2/len(valid)+1e-10).sum(),
                mean_rank=pair_ok.rank_actual.mean(),score_gap=pair.score.mean()-f.score.mean()))
        for h in HORIZONS if method in ANALOG else []:
            sub = f.dropna(subset=[f'y{h}'])
            if len(sub)<8:
                continue
            y=sub[f'y{h}'].to_numpy()
            qs=sub[[f'q10_{h}',f'q50_{h}',f'q90_{h}']].to_numpy()
            err=y[:,None]-qs
            loss=np.maximum(err*np.array([.1,.5,.9]),err*np.array([-.9,-.5,-.1]))
            bands.append(dict(date=date,method=method,h=h,n=len(y),cover=np.mean((y>=qs[:,0])&(y<=qs[:,-1])),
                              lower=np.mean(y<qs[:,0]),upper=np.mean(y>qs[:,-1]),pinball=loss.mean()))
    signals = pd.DataFrame(picks).set_index(['date','method'])
    all_plans = []
    for day in refs['U94'].index:
        for method in list(REFS)+METHODS:
            fallback=False
            if method in refs:
                row=refs[method].loc[day]
            elif (day,method) in signals.index:
                row=signals.loc[(day,method)]
            else:
                row=refs['U94'].loc[day]
                fallback=True
            a=row.a if pd.notna(row.a) else ''
            b=row.b if pd.notna(row.b) else ''
            all_plans.append(dict(date=day,method=method,a=a,wa=.5 if a else 0,b=b,wb=.5 if b else 0,
                                  fallback=fallback))
    plans = pd.DataFrame(all_plans)
    stats, navs, orders, audits = [], [], [], []
    with np.load(cache/(market+'.npz')) as bars:
        di, symbols = pd.DatetimeIndex(bars['dates']),pd.Index(bars['names'])
        opening=pd.DataFrame(bars['open'],index=di,columns=symbols)
        close=pd.DataFrame(bars['close'],index=di,columns=symbols)
    for method,g in plans.groupby('method'):
        entries = [Plan(*r) for r in g[list(Plan._fields)].itertuples(index=False,name=None)]
        for cost,lag in [(15,0),(30,0),(15,1),(30,1)]:
            nav, executed, blocked = simulate(opening,close,entries,FIRST,LAST,cost,lag,record=True)
            for phase,start in [('completo',FIRST),('verifica',VERIFY)]:
                stats.append(dict(method=method,phase=phase,bps=cost,lag=lag,**summary(nav.loc[start:],executed)))
            if (cost,lag)==(15,0):
                navs.append(nav.rename('equity').to_frame().assign(method=method).rename_axis('date').reset_index())
                orders.append(executed.assign(method=method))
                short,_,_=simulate(opening.loc[:CUT],close.loc[:CUT],[r for r in entries if r.date<=CUT],
                                   FIRST,CUT,15,0)
                np.testing.assert_allclose(nav.loc[:CUT],short,rtol=0,atol=1e-8)
                audits.append(dict(method=method,forecast_rows=sum(prefix.method==method),prefix=CUT,
                    max_nav_diff=np.max(abs(nav.loc[:CUT]-short)),blocked_days=blocked))
    result=dict(conti=pd.DataFrame(stats),decisioni=plans,nav=pd.concat(navs),ordini=pd.concat(orders),
                prefisso=pd.DataFrame(audits),selezionati=pd.concat(forecasts),ranking_mensile=pd.DataFrame(metrics),
                intervalli_mensili=pd.DataFrame(bands))
    for label,df in result.items():
        save(df.assign(market=market),out/(label+'_'+market+'.csv.gz'))


def interval(x):
    rng = np.random.default_rng(95261204)
    values=np.asarray(x,float)
    n=len(values)
    ix=(rng.integers(0,n,(5000,(n+5)//6,1))+np.arange(6))%n
    draws=values[ix.reshape(len(ix),-1)[:,:n]].mean(axis=1)
    return np.quantile(draws,[.025,.975])


def consolidate(out):
    def read(label):
        return pd.concat([pd.read_csv(out/(label+'_'+m+'.csv.gz'),parse_dates=['date'])
                          for m in ['EU','USA','TR']],ignore_index=True)
    rank=read('ranking_mensile')
    bands=read('intervalli_mensili')
    rankstats, intervals, comparisons,ecodiff=[],[],[],[]
    navs=read('nav')
    rotations=read('decisioni')
    for phase,start in [('completo',FIRST),('verifica',VERIFY)]:
        for (m,method),g in rank[rank.date>=start].groupby(['market','method']):
            rankstats.append(dict(phase=phase,market=m,method=method,months=len(g),ic=g.ic.mean(),
                quarter=g.quarter.sum()/g.picked.sum(),winner_months=g.winner.sum(),
                top2_share=g.top2.sum()/g.picked.sum(),mean_selected_rank=g.mean_rank.mean(),positions=g.picked.sum()))
        for m,g in rank[rank.date>=start].groupby('market'):
            pivot=g.pivot(index='date',columns='method',values='ic').dropna()
            for a,b in [('FORMA','STATO'),('FORMA','INVERSA'),('FORMA_ATR','FORMA'),('RIDGE_FORMA','RIDGE_STATO'),('RIDGE_FORMA','RIDGE_INVERSA'),('RIDGE_ATR','RIDGE_FORMA')]:
                delta=pivot[a]-pivot[b]
                lo,hi=interval(delta)
                comparisons.append(dict(phase=phase,market=m,a=a,b=b,n=len(delta),
                                        delta_ic=delta.mean(),lower=lo,upper=hi))
        for (m,method,h),g in bands[bands.date>=start].groupby(['market','method','h']):
            intervals.append(dict(phase=phase,market=m,method=method,h=h,n_months=len(g),
                                  **g[['cover','pinball','lower','upper']].mean().to_dict()))
        for m,g in navs.groupby('market'):
            dates=sorted(rotations[(rotations.market==m)&(rotations.date>=start)].date.unique())
            ret=g.pivot(index='date',columns='method',values='equity').loc[dates].pct_change().dropna()
            for a,b in [('FORMA','STATO'),('FORMA','U94'),('FORMA','U91'),('FORMA_ATR','FORMA'),('RIDGE_FORMA','RIDGE_STATO'),('RIDGE_FORMA','RIDGE_INVERSA'),('RIDGE_ATR','RIDGE_FORMA')]:
                delta=ret[a]-ret[b]
                lo,hi=interval(delta)
                ecodiff.append(dict(phase=phase,market=m,a=a,b=b,n=len(delta),mean=delta.mean(),
                                    positive=(delta>0).mean(),lower=lo,upper=hi))
    for label,rows in [('ranking',rankstats),('delta_ic',comparisons),('calibrazione',intervals),
                       ('delta_mensile_netto',ecodiff)]:
        save(pd.DataFrame(rows),out/(label+'.csv'))


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('market',choices=['EU','USA','TR','all'])
    args.add_argument('cache',type=Path)
    args.add_argument('work',type=Path)
    args.add_argument('--out',type=Path,default=HERE/'results')
    opt=args.parse_args()
    opt.out.mkdir(exist_ok=True,parents=True)
    if opt.market=='all':
        consolidate(opt.out)
    else:
        evaluate(opt.market,opt.cache,opt.work,opt.out)
