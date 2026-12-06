"""Formazione del pannello locale e delle etichette con data di maturazione separata."""
import argparse
import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
PARENT=Path(os.environ.get('PERSEO_PERDITE',HERE.parent/'selezione_perdite')).resolve()
sys.path.insert(0,str(PARENT))
from episodi import PROJECT, WORK, market, state, sector_proposals, save
from rosa import multi

FEATURES=['r5','r16','r42','r189','session','downside','sector','native','native_seen']
MARKETS=('USA','EU','TR')


def native_source(name):
    fields=['date','known','score_date','us_score_date','ticker','eligible','rank']
    files=sorted((PROJECT/'u76/results'/name).glob('CANDIDATI_[0-9][0-9][0-9][0-9].csv.gz'))
    src=pd.concat([pd.read_csv(f,usecols=fields,parse_dates=fields[:4]) for f in files],ignore_index=True)
    family=market.metadata(name).family
    src=src[src.eligible & src['rank'].notna() & src.ticker.isin(family.index)].copy()
    src['family']=src.ticker.map(family)
    src['stamp']=src[fields[1:4]].max(axis=1)
    return src, family


def native_values(native,family,day,tickers):
    pool=native[(native.date<=day)&(native.stamp<day)]
    if not len(pool):return np.full(len(tickers),.5),np.zeros(len(tickers))
    pool=pool[pool.date.eq(pool.date.max())]
    scores=(-pool.groupby('family')['rank'].min()).rank(pct=True)
    values=family.reindex(tickers).map(scores)
    return values.fillna(.5).to_numpy(),values.notna().to_numpy(dtype=float)


def covered_sum(a):
    return np.where(np.isfinite(a).sum(axis=0)>=.8*len(a),np.nansum(a,axis=0),np.nan)


def form(name,span,out):
    base=state(name,span)
    _,_,forecast,_=sector_proposals(base,WORK/'corrette')
    native,family=native_source(name)
    with np.load(WORK/'corrette'/(name+'.npz')) as bars:
        n=pd.DatetimeIndex(bars['dates']).searchsorted(base.days[-1],side='right')
        calendar=pd.DatetimeIndex(bars['dates'][:n])
        ids=pd.Index(bars['names'])
        cl,op=bars['close'][:n],bars['open'][:n]
    lr=np.diff(np.log(cl),axis=0,prepend=np.full((1,len(ids)),np.nan))
    bm=ids.get_loc(market.BM[name])
    tables=[]
    for date,group in forecast.groupby('date'):
        t=calendar.get_loc(date)
        if t<252:continue
        pool=group.set_index('ticker').sort_index().copy()
        ix=ids.get_indexer(pool.index)
        pool['ms']=multi(lr[t-252:t,ix]-lr[t-252:t,bm,None])
        pool=pool.dropna(subset=['SETTORI','ms'])
        old=group.old.iat[0]
        if old not in pool.index or len(pool)<10:continue
        top=pool.ms.drop(old).sort_values(ascending=False,kind='stable').iloc[:3]
        ix=ids.get_indexer(pool.index)
        obs=lr[t-252:t,ix]
        features={}
        for key,lo,hi in [('r5',247,252),('r16',231,247),('r42',189,231),('r189',0,189)]:
            features[key]=covered_sum(obs[lo:hi])
        over=np.log(op[t-21:t,ix]/cl[t-22:t-1,ix])
        intra=np.log(cl[t-21:t,ix]/op[t-21:t,ix])
        features['session']=covered_sum(over-intra)
        neg=np.minimum(np.expm1(obs[-63:]),0.)**2
        nobs=np.isfinite(neg).sum(axis=0)
        features['downside']=np.where(nobs>=.8*63,np.sqrt(np.nansum(neg,axis=0)/np.maximum(1,nobs)),np.nan)
        features['sector']=pool.SETTORI.to_numpy()
        values=pd.DataFrame(features,index=pool.index).rank(pct=True).fillna(.5)
        values['native'],values['native_seen']=native_values(native,family,date,pool.index)
        values['rank']=0
        values.loc[top.index,'rank']=[1,2,3]
        values['incumbent']=values.index==old
        values['ms']=pool.ms
        values['keep']=group.keep.iat[0];values['old']=old
        a,b=base.plans.loc[date,['a','b']]
        w=base.plans.at[date,'quota_a_se_coppia']
        w=w if np.isfinite(w) else .5
        values['weight']=w if a==old else 1-w
        j=base.plans.index.searchsorted(date,side='right')
        end=base.plans.index[j] if j<len(base.plans) else pd.NaT
        values['ret']=op[calendar.get_loc(end),ix]/op[t,ix]-1 if pd.notna(end) else np.nan
        values['date']=date;values['known']=calendar[t-1];values['end']=end;values['market']=name
        tables.append(values.rename_axis('ticker').reset_index())
    result=pd.concat(tables,ignore_index=True)
    assert (result.known<result.date).all() and not result.duplicated(['date','ticker']).any()
    # Independent parity with the exact archived shortlist used in the previous research.
    old_file=PARENT/'risultati'/f'rose_{name}.csv'
    old=pd.read_csv(old_file,parse_dates=['date']).query("rule=='MULTISCALA'").sort_values(['date','rank'])
    old=old[old.date<=base.days[-1]]
    short=result[result['rank']>0].sort_values(['date','rank'])
    assert short[['date','ticker','rank','old']].reset_index(drop=True).equals(old[['date','ticker','rank','old']].reset_index(drop=True))
    save(result,out/f'pannello_{name}_{span}.csv.gz')
    if span=='prefix':
        full=read_one(out,name,'full')
        small=read_one(out,name,'prefix')
        until=full[full.date<=base.days[-1]].reset_index(drop=True)
        pd.testing.assert_frame_equal(small.drop(columns=['ret','end']),until.drop(columns=['ret','end']),rtol=1e-12,atol=1e-13)
        assert np.array_equal(small.end.notna(),until.end.le(base.days[-1]).to_numpy())
        ok=small.end.notna()
        pd.testing.assert_frame_equal(small.loc[ok,['ret','end']],until.loc[ok,['ret','end']])


def read_one(out,name,span):
    return pd.read_csv(out/f'pannello_{name}_{span}.csv.gz',parse_dates=['date','known','end'],float_precision='round_trip')


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('market',choices=MARKETS);a.add_argument('out',type=Path)
    p=a.parse_args();p.out.mkdir(exist_ok=True,parents=True)
    for span in ('full','prefix'):form(p.market,span,p.out)
