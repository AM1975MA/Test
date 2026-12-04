"""Tradable families, historical cluster veto and expanding local active-return fits."""
from pathlib import Path
import argparse
import sys
import warnings

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
OUT = HERE / 'results'
sys.path[:0] = [str(PROJECT/'u92'), str(PROJECT/'u46')]
from bars import metadata
from universe import cluster_sample

BM = {'EU':'EXSA.DE','USA':'SPY','TR':'IE00B5BMR087'}
LAST = pd.Timestamp('2026-11-02')
FEATURES = ['mom6','mom12','resid6','high_rel','recent','peer','efficiency','atr']
SAFE = ['ticker','family','cluster','bm_cluster','market_on','positive','mom252','resid6','forecast']


def calendar(market, dates):
    official = pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date'])
    listed = pd.DatetimeIndex(official.loc[official.market.eq(market),'date'])
    first = dates[~dates.to_period('M').duplicated()]
    return first[first.year<2020].union(listed.intersection(dates)).sort_values()


def frame(market, cache, cut):
    cat = metadata(market)
    with np.load(cache/(market+'.npz')) as file:
        dates = pd.DatetimeIndex(file['dates'])
        n = dates.searchsorted(cut,side='right')
        dates = dates[:n]
        names = pd.Index(file['names'])
        o,h,l,c,v = [file[k][:n] for k in ['open','high','low','close','volume']]
    bm = names.get_loc(BM[market])
    cal = calendar(market,dates)
    pieces=[]
    for z,day in enumerate(cal):
        k=dates.get_loc(day)
        if k<127:
            continue
        prices=c[k-127:k]
        dlog=np.diff(np.log(prices),axis=0)
        obs=np.isfinite(dlog).sum(axis=0)
        ids=np.flatnonzero(np.isfinite(prices[-1]) & (obs>=100))
        if bm not in ids or len(ids)<8:
            continue
        value=np.nanmedian(v[k-63:k,ids]*c[k-63:k,ids],axis=0)
        reps=pd.DataFrame({'idx':ids,'ticker':names[ids],'obs':obs[ids],'adv':value})
        reps['family']=reps.ticker.map(cat.family)
        reps=reps.sort_values(['obs','adv','ticker'],ascending=[False,False,True]).drop_duplicates('family')
        # Keep the actual benchmark available even when another line represents its family.
        union=np.unique(np.r_[reps.idx.to_numpy(),bm])
        local,labels,_=cluster_sample(dlog[:,union],np.ones(len(union),bool))
        js=union[local]
        if bm not in js:
            continue
        cluster_bm=labels[js==bm][0]
        keep=np.isin(js,reps.idx)
        js,labels=js[keep],labels[keep]
        beta_window=dlog[:,js]
        market_return=dlog[:,bm,None]
        paired=np.isfinite(beta_window)&np.isfinite(market_return)
        xx=np.where(paired,market_return,np.nan)
        yy=np.where(paired,beta_window,np.nan)
        dx=xx-np.nanmean(xx,axis=0)
        beta=np.nansum(dx*(yy-np.nanmean(yy,axis=0)),axis=0)/np.maximum(np.nansum(dx**2,axis=0),1e-12)
        residual=yy-beta*xx
        residual6=np.nanmean(residual[:-21],axis=0)*np.sqrt(105)/(np.nanstd(residual[:-21],axis=0)+1e-4)
        rel=prices[:,js]/prices[:,bm,None]
        delta=prices[-1,js]/prices[0,js]-1
        high_rel=rel[-1]/np.nanmax(rel,axis=0)-1
        mom6=prices[-22,js]/prices[0,js]-1
        mom12=(c[k-22,js]/c[k-253,js]-1) if k>=253 else np.full(len(js),np.nan)
        mom252=(c[k-1,js]/c[k-253,js]-1) if k>=253 else np.full(len(js),np.nan)
        recent=prices[-1,js]/prices[-22,js]-1
        group=pd.DataFrame({'cluster':labels,'mom6':mom6})
        total=group.groupby('cluster').mom6.transform('sum')
        count=group.groupby('cluster').mom6.transform('count')
        peer=(total-group.mom6)/(count-1).replace(0,np.nan)
        tr=np.maximum.reduce([h[k-63:k,js]-l[k-63:k,js],abs(h[k-63:k,js]-c[k-64:k-1,js]),abs(l[k-63:k,js]-c[k-64:k-1,js])])
        atr=np.nanmean(tr[-14:],axis=0)/np.maximum(np.nanmean(tr,axis=0),1e-10)
        efficiency=np.nansum(yy[-63:],axis=0)/(np.nansum(abs(yy[-63:]),axis=0)+1e-10)
        g=pd.DataFrame(dict(ticker=names[js],cluster=labels,bm_cluster=cluster_bm,positive=delta>0,
            mom6=mom6,mom12=mom12,resid6=residual6,high_rel=high_rel,recent=recent,
            peer=peer.to_numpy(),efficiency=efficiency,atr=atr,mom252=mom252))
        g['family']=g.ticker.map(cat.family)
        g['market_on']=k>=200 and c[k-1,bm]>np.nanmean(c[k-200:k,bm])
        # Training and attribution targets are kept out of all feature and eligibility calculations.
        g['date']=day
        g['known']=dates[k-1]
        g['end']=cal[z+1] if z+1<len(cal) else pd.NaT
        g['ret']=np.nan
        g['bm_ret']=np.nan
        if z+1<len(cal):
            q=dates.get_loc(cal[z+1])
            g['ret']=o[q,js]/o[k,js]-1
            g['bm_ret']=o[q,bm]/o[k,bm]-1
        pieces.append(g)
    return pd.concat(pieces,ignore_index=True)


def fit(data):
    ranks=data.groupby('date')[FEATURES].rank(pct=True).fillna(.5)-.5
    x=np.column_stack([np.ones(len(ranks)),ranks.to_numpy()])
    y=(data.ret-data.bm_ret).clip(-.20,.20).to_numpy()
    gram=np.zeros((x.shape[1],x.shape[1]))
    rhs=np.zeros(x.shape[1])
    sums=[]
    for day,ix in data.groupby('date').indices.items():
        obs=ix[np.isfinite(y[ix])]
        if len(obs)>=8:
            a=x[obs]
            sums.append((data.end.iloc[ix[0]],a.T@a/len(a),a.T@y[obs]/len(a)))
    sums.sort(key=lambda t:t[0])
    p=0
    data['forecast']=np.nan
    audit=[]
    penal=np.diag([0.]+[.04]*len(FEATURES))
    for day,ix in data.groupby('date').indices.items():
        while p<len(sums) and sums[p][0]<day:
            gram+=sums[p][1]
            rhs+=sums[p][2]
            p+=1
        if p>=24:
            coeff=np.linalg.solve(gram/p+penal,rhs/p)
            data.loc[ix,'forecast']=x[ix]@coeff
            audit.append(dict(date=day,last_training_end=sums[p-1][0],training_months=p,
                              **dict(zip(['intercept',*FEATURES],coeff))))
    return data,pd.DataFrame(audit)


def run(market,cache,cut):
    with warnings.catch_warnings(),np.errstate(all='ignore'):
        warnings.simplefilter('ignore', RuntimeWarning)
        data,weights=fit(frame(market,cache,cut))
    assert (data.known<data.date).all() and (weights.last_training_end<weights.date).all()
    tag='' if cut==LAST else '_prefix'
    data.to_pickle(cache/(market+tag+'.pkl'))
    weights.to_csv(cache/(market+tag+'_coeff.csv'),index=False)


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('market',choices=BM)
    args.add_argument('cache',type=Path)
    args.add_argument('--cut',default=str(LAST.date()))
    opt=args.parse_args()
    run(opt.market,opt.cache,pd.Timestamp(opt.cut))
