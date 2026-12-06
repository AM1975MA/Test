"""Esposizioni point-in-time a quattro rendimenti settimanali."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from dati import market, MARKETS, WORK, state, read_one, save

DRIVER=['SPY','IEF','GLD','DBC']
F=['beta_'+s for s in DRIVER]+['trend_'+s for s in DRIVER]
KEY=['market','date','ticker']


def weekly(name,cutoff,cols=None):
    with np.load(WORK/'corrette'/f'{name}.npz') as raw:
        ix=pd.DatetimeIndex(raw['dates'])
        n=ix.searchsorted(cutoff,side='right')
        names=pd.Index(raw['names'])
        px=raw['close'][:n]
        if cols is not None:
            px=px[:,names.get_indexer(cols)];names=cols
        frame=pd.DataFrame(px,index=ix[:n],columns=names)
    return np.log(frame.resample('W-FRI').last()).diff()


def exposures(x,y):
    mask=np.isfinite(y)&np.isfinite(x).all(axis=1)[:,None]
    patterns,group=np.unique(mask.T,axis=0,return_inverse=True)
    b=np.zeros((y.shape[1],4));usable=np.zeros(y.shape[1],bool)
    for i,ok in enumerate(patterns):
        if ok.sum()<36:continue
        X=x[ok]; X=X-X.mean(axis=0)
        sx=X.std(axis=0)
        if (sx<1e-12).any():continue
        X=X/sx
        members=np.flatnonzero(group==i)
        Y=y[ok][:,members];Y=Y-Y.mean(axis=0)
        sy=Y.std(axis=0);valid=sy>1e-12
        if not valid.any():continue
        b[members[valid]]=np.linalg.solve(X.T@X+4*np.eye(4),X.T@(Y[:,valid]/sy[valid])).T
        usable[members[valid]]=True
    return np.tanh(b),usable


def prepare(out,name,span):
    cutoff=state(name,span).days[-1]
    d=read_one(out,name,span)
    drivers=weekly('USA',cutoff,DRIVER)
    assets=weekly(name,cutoff)
    assets=assets.subtract(assets[market.BM[name]],axis=0)
    rows=[]
    for date,g in d.groupby('date'):
        x=drivers.loc[drivers.index<date].tail(52)
        y=assets.reindex(index=x.index,columns=g.ticker).to_numpy()
        b,ok=exposures(x.to_numpy(),y)
        last=x.tail(13).to_numpy()
        norm=np.linalg.norm(last-last.mean(axis=0),axis=0)
        trend=np.tanh(np.divide(last.sum(axis=0),norm,out=np.zeros(4),where=np.isfinite(norm)&(norm>1e-12))) if len(last)==13 else np.zeros(4)
        v=g[KEY].copy();v[F]=np.column_stack([b,b*trend]);v['factor_available']=ok
        rows.append(v)
    frame=pd.concat(rows,ignore_index=True)
    save(frame,out/f'fattori_input_{name}_{span}.csv.gz')
    return frame


def augment(data,out,span):
    panels=[pd.read_csv(out/f'fattori_input_{m}_{span}.csv.gz',parse_dates=['date']) for m in MARKETS]
    result=data.merge(pd.concat(panels)[KEY+F],on=KEY,how='left',validate='one_to_one',sort=False)
    assert result[F].notna().all().all()
    return result


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('market',choices=MARKETS);a.add_argument('out',type=Path);args=a.parse_args()
    full=prepare(args.out,args.market,'full');prefix=prepare(args.out,args.market,'prefix')
    pd.testing.assert_frame_equal(prefix,full[full.date<='2024-06-14'].reset_index(drop=True))
