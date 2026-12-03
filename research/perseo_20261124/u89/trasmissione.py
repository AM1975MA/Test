"""Previsioni da fattori USA, stimate da zero a ogni data di decisione."""
from pathlib import Path
import argparse
import sys
import numpy as np
import pandas as pd
from archivi_u89 import PROJECT, BEGIN, MARKETS, bars, ranks, save

METHODS=('LOCALE','LOCALE_CASH','GLOBALE','GLOBALE_CASH')

def weekly_close(closes):
    # A Friday row describes a finished week. Accept the latest closing within that week.
    return closes.resample('W-FRI').last()

def targets(op,cl,fridays,normalize=True):
    # Each historical forecast is considered after Friday's close. Its label starts
    # at the first local session strictly afterwards and matures four weeks later.
    starts=op.index.searchsorted(fridays,side='right')
    m=len(fridays); out=np.full((m,op.shape[1]),np.nan)
    maturity=np.full(m,np.datetime64('NaT'),dtype='datetime64[ns]')
    vol=np.log(cl).diff().rolling(63,min_periods=50).std()*np.sqrt(20)
    for k in range(m-4):
        a,b=starts[k],starts[k+4]
        if a==0 or b>=len(op):continue
        sigma=vol.iloc[a-1].to_numpy()
        ret=op.iloc[b].to_numpy()/op.iloc[a].to_numpy()-1
        out[k]=np.divide(ret,sigma,out=np.full_like(ret,np.nan),where=sigma>.0001) if normalize else ret
        maturity[k]=op.index[b].to_datetime64()
    return out,maturity

def factors(us_weekly, us_group, day):
    # The same past-only PCA basis is used for both training and prediction.
    tick=us_group.sort_values(['rank','ticker']).drop_duplicates('family').ticker
    past=us_weekly.loc[us_weekly.index<day,tick].iloc[-108:]
    w=np.log(past).diff().iloc[1:]
    valid=(w.notna().mean()>=.90)&(w.std()>1.e-5)&w.iloc[-4:].notna().all()
    w=w.loc[:,valid]
    if len(w.columns)<10 or len(w)<56:raise ValueError(f'Pochi dati USA al {day}')
    z=((w-w.mean())/w.std()).fillna(0.).to_numpy()
    _,_,vt=np.linalg.svd(z,full_matrices=False)
    components=pd.DataFrame(z@vt[:4].T,index=w.index)
    return components.rolling(4,min_periods=4).sum().dropna()

def fit(features,labels,ends,week_index,day):
    indexes=week_index.get_indexer(features.index)
    assert (indexes>=0).all() and features.index[-1]<day
    mature=(~np.isnat(ends[indexes]))&(ends[indexes]<day.to_datetime64())
    if not mature.any():raise ValueError('Nessuna etichetta maturata')
    y=labels[indexes[mature]]
    x=features.to_numpy()
    xtrain=x[mature]
    mean=xtrain.mean(axis=0);sd=xtrain.std(axis=0)
    xtrain=(xtrain-mean)/sd; query=(x[-1]-mean)/sd
    valid=np.isfinite(y)
    n=valid.sum(axis=0)
    vals=np.where(valid,y,0.)
    # Center each fit over its own available weeks. Penalize slopes, never intercept.
    count=np.maximum(n,1)
    xm=(xtrain.T@valid).T/count[:,None]
    ym=vals.sum(axis=0)/count
    gram=np.einsum('ti,tj,ta->aij',xtrain,xtrain,valid.astype(float),optimize=True)
    gram-=n[:,None,None]*xm[:,:,None]*xm[:,None,:]
    gram+=count[:,None,None]*np.eye(xtrain.shape[1])
    cross=(xtrain.T@vals).T-n[:,None]*xm*ym[:,None]
    coef=np.linalg.solve(gram,cross[:,:,None])[:,:,0]
    pred=ym+((query[None,:]-xm)*coef).sum(axis=1)
    pred[n<52]=np.nan
    return pred,n,pd.Timestamp(ends[indexes[mature]].max())

def build(cache,raw_target=False):
    sys.path.insert(0,str(PROJECT/'u87_selezione'))
    import fonti
    cluster=fonti.u46(cache)
    _,uc=bars(cache,'USA');uw=weekly_close(uc)
    ur=ranks('USA')
    available={d:g for d,g in ur.groupby('date')}
    # Use the US universe already known by the local decision, even if US and
    # European rotation days differ. Each row has an explicit vintage.
    dates_us=sorted(available)
    audit=[];plans=[];predictions=[]
    for market in MARKETS:
        op,cl=bars(cache,market)
        cand=ranks(market)
        y,ends=targets(op,cl,uw.index,normalize=not raw_target)
        logr=np.log(cl).diff()
        decision_dates=sorted(cand.loc[cand.date>=BEGIN,'date'].unique())
        for day in decision_dates:
            day=pd.Timestamp(day)
            ref=max(d for d in dates_us if d<=day)
            src=available[ref]; src=src[(src.known<day)&(src.score_date<day)]
            feat=factors(uw,src,day)
            values,counts,mature=fit(feat,y,ends,uw.index,day)
            assert mature<day
            g=cand[cand.date.eq(day)].sort_values(['rank','ticker']).drop_duplicates('family').copy()
            k=cl.index.get_loc(day)
            reps=g.ticker.tolist()
            fresh=cl.iloc[k-3:k][reps].notna().any().to_numpy()
            valid,groups,_=cluster(logr.iloc[k-126:k][reps].to_numpy(),fresh)
            g=g.iloc[valid].copy()
            g['cluster']=groups
            idx=cl.columns.get_indexer(g.ticker)
            g['forecast']=values[idx];g['weeks']=counts[idx]
            g=g.dropna(subset=['forecast'])
            if len(g)<2:raise ValueError((market,day))
            predictions.append(g[['date','ticker','family','cluster','rank','forecast','weeks']].assign(market=market,latest_label=mature,us_close_week=feat.index[-1]))
            audit.append(dict(market=market,date=day,families=len(g),clusters=g.cluster.nunique(),latest_label=mature,us_week=feat.index[-1],us_roster=ref))
            for method in METHODS:
                order=(g.sort_values(['forecast','rank','ticker'],ascending=[False,True,True]) if method.startswith('GLOBALE')
                       else g.sort_values(['rank','ticker']))
                a=order.iloc[0]; b=order[order.cluster.ne(a.cluster)].iloc[0]
                for leg,row in enumerate([a,b],1):
                    weight=.5 if not method.endswith('CASH') or row.forecast>0 else 0.
                    plans.append(dict(market=market,date=day,method=method,leg=leg,ticker=row.ticker,family=row.family,cluster=row.cluster,forecast=row.forecast,weight=weight))
    suffix='_RENDIMENTO' if raw_target else ''
    save(pd.DataFrame(plans),f'PIANI{suffix}.csv')
    save(pd.DataFrame(audit),f'AUDIT_FIT{suffix}.csv')
    save(pd.concat(predictions),f'PREVISIONI{suffix}.csv.gz')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('--rendimento',action='store_true');a=p.parse_args()
    build(a.cache.resolve(),a.rendimento)
