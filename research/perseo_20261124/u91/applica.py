"""Corregge coppie e controlla ogni acquisto U90 secondo il perimetro del 3 dicembre."""
import argparse
import sys
from pathlib import Path
import numpy as np
import pandas as pd

from cataloghi import HERE, PROJECT, OUT, save
from panieri import Panieri
from omologhi import candidate_snapshot
sys.path.insert(0,str(PROJECT/'u46'))
from universe import cluster_sample

BENCHMARK = {'USA':'SPY','EU':'EXSA.DE','TR':'IE00B5BMR087'}


def rotation_scores(market, dates):
    fields=['date','ticker','eligible','rank','score','known','score_date']
    frames=[pd.read_csv(p,usecols=fields,parse_dates=['date','known','score_date'])
            for p in sorted((PROJECT/f'u76/results/{market}').glob('CANDIDATI_[0-9][0-9][0-9][0-9].csv.gz'))]
    rows=pd.concat(frames,ignore_index=True)
    by_month=pd.Series(dates.to_numpy(),index=dates.to_period('M'))
    formation=rows.pop('date')
    rows['date']=formation.dt.to_period('M').map(by_month)
    rows['known']=rows[['known','score_date']].max(axis=1)
    assert rows.date.notna().all() and (formation<=rows.date).all() and (rows.known<rows.date).all()
    cluster=pd.read_csv(PROJECT/f'u87_selezione/results/CANDIDATI_{market}.csv.gz',
                        usecols=['date','ticker','cluster','family'],parse_dates=['date'])
    source=rows.merge(cluster,on=['date','ticker'],validate='one_to_one')
    assert len(source)==len(rows)
    return {d:g.set_index('ticker') for d,g in source.groupby('date')}


def rebuild_missing(snapshot, day, close, returns):
    """Quando U87 non registrava alcun cluster, ricostruire U46 sui dati passati."""
    if snapshot.cluster.ge(0).any():
        return snapshot,'U87'
    candidates=snapshot[snapshot.eligible & snapshot['rank'].notna()]
    reps=candidates.sort_values('rank',kind='stable').drop_duplicates('family').index
    reps=reps[reps.isin(close.columns)]
    pos=close.index.searchsorted(day)
    h=returns.iloc[max(0,pos-126):pos][reps].to_numpy()
    fresh=close.iloc[max(0,pos-3):pos][reps].notna().any().to_numpy()
    ids,labels,_=cluster_sample(h,fresh)
    result=snapshot.copy()
    result.loc[reps[ids],'cluster']=labels
    return result,'U46_RICOSTRUITO'


def broad_market(close, day, benchmark):
    hist=close.loc[close.index.to_period('M')<day.to_period('M'),benchmark]
    endings=hist.groupby(hist.index.to_period('M')).tail(1).tail(10)
    if len(endings)<10 or endings.isna().any():
        return np.nan
    return float(endings.iloc[-1]/endings.mean()-1)


def weight_signal(op,cl,day,chosen):
    if any(t is None or t not in op for t in chosen):
        return np.nan, np.nan, 0
    pair=list(chosen)
    pos=op.index.searchsorted(day)
    left=max(0,pos-63)
    opens=op[pair].iloc[left:pos]
    closes=cl[pair].iloc[left:pos]
    # The previous close of the first observation may precede the 63-day window.
    previous=cl[pair].iloc[max(0,left-1):pos].shift(1).reindex(opens.index)
    common=(np.log(opens/previous).clip(-.1,.1)+np.log(closes/opens).clip(-.1,.1)).dropna()
    if len(common)<50:
        return np.nan,np.nan,len(common)
    a,b=common.sum()
    if abs(a-b)<1e-12:
        return np.nan,np.nan,len(common)
    first=2/3 if a>b else 1/3
    return first,1-first,len(common)


def audit_market(universes, market, cache):
    parent=pd.read_csv(PROJECT/f'u90/risultati/SEGNALI_{market}.csv',parse_dates=['date']).set_index('date')
    ranked=rotation_scores(market,parent.index)
    with np.load(cache/f'{market}.npz') as raw:
        days=pd.DatetimeIndex(raw['dates'])
        op,cl=(pd.DataFrame(raw[k],index=days,columns=raw['names']) for k in ('op','cl'))
    if market=='USA':
        new=pd.read_csv(HERE/'fonti/nuovi_usa_ohlc.csv',parse_dates=['date'])
        op=op.join(new.pivot(index='date',columns='ticker',values='open'))
        cl=cl.join(new.pivot(index='date',columns='ticker',values='close'))
    ledger=pd.read_csv(PROJECT/f'u90/risultati/ORDINI_{market}.csv.gz',parse_dates=['date']).query(
        "method=='MOMENTUM_2020' and bps==15 and lag==0 and signed_notional>0")
    live=universes.universo(market)
    plans=[]; buys=[]; fresh_plans=[]
    returns=np.log(cl).diff()
    benchmark=BENCHMARK[market]
    universes.verifica_ordini(market,[benchmark])
    for day,event in parent.iterrows():
        snapshot,origin=rebuild_missing(ranked[day],day,cl,returns)
        snapshot=candidate_snapshot(market,snapshot,day,cl)
        ranked[day]=snapshot
        new,state=universes.nuova_selezione(market,snapshot,day)
        wa,wb,n=weight_signal(op,cl,day,new) if len(new)==2 else (np.nan,np.nan,0)
        actual=new if len(new)==2 else [None,None]
        fresh_plans.append(dict(market=market,date=day,known=snapshot.known.max(),a=actual[0],b=actual[1],
                                esito=state,origine_cluster=origin,
                                cluster_a=snapshot.at[new[0],'cluster'] if new else None,
                                cluster_b=snapshot.at[new[1],'cluster'] if new else None,
                                quota_a_se_coppia=wa,quota_b_se_coppia=wb,osservazioni=n,
                                benchmark_riserva=benchmark,trend_riserva=broad_market(cl,day,benchmark)))
        original=[None if pd.isna(t) else t for t in [event.a,event.b]]
        chosen,why=universes.coppia(market,original,snapshot,day)
        wa,wb,n=weight_signal(op,cl,day,chosen)
        plans.append(dict(market=market,date=day,known=snapshot.known.max(),a_old=original[0],b_old=original[1],
                          a=chosen[0],b=chosen[1],esito_a=why[0],esito_b=why[1],
                          cluster_a=snapshot.at[chosen[0],'cluster'] if chosen[0] else None,
                          cluster_b=snapshot.at[chosen[1],'cluster'] if chosen[1] else None,
                          quota_a_se_coppia=wa,quota_b_se_coppia=wb,osservazioni=n))
    for trade in ledger.itertuples():
        day=parent.index[parent.index.searchsorted(trade.date,side='right')-1]
        snapshot=ranked[day]
        if trade.ticker in live.index:
            replacement,why=trade.ticker,'gia_conforme'
        else:
            # Diagnosi per gamba: mantiene l'altra posizione del piano quando nota.
            pair=[None if pd.isna(t) else t for t in parent.loc[day,['a','b']]]
            other=next((target for target in pair if target and target!=trade.ticker),None)
            result,reasons=universes.coppia(market,[trade.ticker,other],snapshot,day)
            replacement,why=result[0],reasons[0]
        buys.append(dict(market=market,date=trade.date,rotazione=day,originale=trade.ticker,
                         acquisto_conforme=trade.ticker in live.index,sostituto=replacement,esito=why,
                         controvalore_storico=trade.signed_notional))
    return plans,buys,fresh_plans


def main(cache):
    policy=Panieri()
    plans=[]; audits=[]; new_plans=[]
    for market in ('USA','EU','TR'):
        local,orders,new=audit_market(policy,market,cache)
        plans.extend(local); audits.extend(orders); new_plans.extend(new)
    save(pd.DataFrame(plans),'piani_rotazioni.csv')
    save(pd.DataFrame(new_plans),'selezione_regionale.csv')
    save(pd.DataFrame(audits),'audit_acquisti.csv.gz')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('quotazioni',type=Path)
    main(parser.parse_args().quotazioni)
