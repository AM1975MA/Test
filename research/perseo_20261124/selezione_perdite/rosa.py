"""Verifica di copertura del decile su rose di tre, con riferimento ipergeometrico."""
from math import comb
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from episodi import WORK, market, state, sector_proposals, save

RULES=('MULTISCALA','SETTORI')


def multi(r):
    parts=[]
    for h in (63,126,252):
        sample=r[-h:]
        n=np.isfinite(sample).sum(axis=0)
        mean=np.divide(np.nansum(sample,axis=0),n,out=np.zeros_like(n,dtype=float),where=n>0)
        norm=np.sqrt(np.nansum((sample-mean)**2,axis=0))
        ok=(n>=.8*h)&(norm>0)
        z=np.divide(np.nansum(sample,axis=0),norm,out=np.full(len(n),np.nan),where=ok)
        parts.append(np.tanh(z))
    return np.where(np.isfinite(r[-1]),np.mean(parts,axis=0),np.nan)


def test(name,span):
    base=state(name,span)
    cache=WORK/'corrette'
    _,_,forecast,_=sector_proposals(base,cache)
    with np.load(cache/(name+'.npz')) as bars:
        n=pd.DatetimeIndex(bars['dates']).searchsorted(base.days[-1],side='right')
        calendar=pd.DatetimeIndex(bars['dates'][:n])
        ids=pd.Index(bars['names'])
        px=bars['close'][:n];op=bars['open'][:n]
    lr=np.diff(np.log(px),axis=0,prepend=np.full((1,len(ids)),np.nan))
    benchmark=ids.get_loc(market.BM[name])
    decisions=[];outcomes=[];audits=[]
    for date,group in forecast.groupby('date'):
        pool=group.set_index('ticker').sort_index().copy()
        t=calendar.get_loc(date)
        mark=dict(market=name,date=date,parent_observed=True)
        if t<252:
            audits.append(dict(**mark,reason='storia insufficiente'))
            continue
        past=lr[t-252:t,ids.get_indexer(pool.index)]-lr[t-252:t,benchmark,None]
        pool['MULTISCALA']=multi(past)
        pool=pool.dropna(subset=list(RULES))
        old=group.old.iloc[0]
        if old not in pool.index or len(pool)<10:
            audits.append(dict(**mark,reason='universo o titolare senza score'))
            continue
        rankings={}
        for rule in RULES:
            top=pool[rule].drop(old).sort_values(ascending=False,kind='stable').iloc[:3]
            rankings[rule]=top.index.tolist()
            for rank,(ticker,score) in enumerate(top.items(),1):
                decisions.append(dict(market=name,date=date,known=calendar[t-1],old=old,rule=rule,
                                      rank=rank,ticker=ticker,score=score,old_score=pool.at[old,rule],universe=len(pool)))
        j=base.plans.index.searchsorted(date,side='right')
        if j==len(base.plans):
            audits.append(dict(**mark,reason='nessun piano successivo osservato'))
            continue
        end=base.plans.index[j]
        ix=ids.get_indexer(pool.index)
        ret=pd.Series(op[calendar.get_loc(end),ix]/op[t,ix]-1,index=pool.index).dropna()
        needed=[old]+rankings['MULTISCALA']+rankings['SETTORI']
        if len(ret)<10 or not set(needed).issubset(ret.index):
            audits.append(dict(**mark,reason='quotazioni degli estremi mancanti'))
            continue
        audits.append(dict(**mark,reason='valutato'))
        threshold=ret.nlargest(int(np.ceil(.10*len(ret)))).iloc[-1]
        top10=ret>=threshold
        available=top10.drop(old)
        N,K=len(available),int(available.sum())
        chance=1-comb(N-K,3)/comb(N,3)
        for rule,names in rankings.items():
            outcomes.append(dict(market=name,date=date,end=end,rule=rule,n=N+1,top10=K+int(top10[old]),
                                 hit=bool(top10[names].any()),first=bool(top10[names[0]]),
                                 winner=bool(ret[names].max()==ret.max()),chance=chance,old_hit=bool(top10[old])))
    tracked=set(forecast.date)
    for date,row in base.plans.iterrows():
        if date not in tracked:
            audits.append(dict(market=name,date=date,parent_observed=False,
                               reason='nessuna coppia' if pd.isna(row.a) else 'rosa genitore assente'))
    return tuple(pd.DataFrame(d) for d in (decisions,outcomes,audits))


def run(name,out):
    d,f,a=test(name,'full')
    ds,fs,_=test(name,'prefix')
    cutoff=pd.Timestamp('2024-06-14')
    pd.testing.assert_frame_equal(ds,d[d.date<=cutoff].reset_index(drop=True))
    pd.testing.assert_frame_equal(fs,f[f.end<=cutoff].reset_index(drop=True))
    for stem,x in [('rose',d),('esiti_rose',f),('audit_rose',a)]:
        save(x,out/f'{stem}_{name}.csv')


def summary(out):
    data=pd.concat([pd.read_csv(out/f'esiti_rose_{m}.csv',parse_dates=['date']) for m in market.MARKETS])
    rng=np.random.default_rng(20261206)
    grid=pd.period_range('2020-01','2026-10',freq='M')
    starts=rng.integers(len(grid),size=(12000,(len(grid)+5)//6))
    ix=((starts[:,:,None]+np.arange(6))%len(grid)).reshape(len(starts),-1)[:,:len(grid)]
    records=[];scores=[]
    for (m,rule),g in data.groupby(['market','rule']):
        d=g.assign(delta=g.hit-g.chance).groupby(g.date.dt.to_period('M')).agg(total=('delta','sum'),n=('hit','size')).reindex(grid,fill_value=0)
        assert d.n.sum()==len(g)
        bs=d.total.to_numpy()[ix].sum(axis=1)/d.n.to_numpy()[ix].sum(axis=1)
        mean=(g.hit-g.chance).mean(); se=bs.std(ddof=1)
        scores.append((bs-mean)/se)
        records.append(dict(market=m,rule=rule,n=len(g),hits=g.hit.sum(),rate=g.hit.mean(),chance=g.chance.mean(),
                            delta=mean,se=se,first=g['first'].sum(),winner=g.winner.sum(),held_top=g.old_hit.sum(),
                            hits_when_held_out=(g.hit&~g.old_hit).sum(),hits_also_held=(g.hit&g.old_hit).sum(),
                            delta_without2025=(g.hit-g.chance)[g.date.dt.year!=2025].mean()))
    critical=np.quantile(np.abs(scores).max(axis=0),.95)
    df=pd.DataFrame(records)
    df['low']=df.delta-critical*df.se;df['high']=df.delta+critical*df.se
    save(df,out/'sintesi_rose.csv')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=[*market.MARKETS,'sintesi'])
    p.add_argument('out',type=Path)
    a=p.parse_args()
    if a.market=='sintesi':summary(a.out)
    else:run(a.market,a.out)
