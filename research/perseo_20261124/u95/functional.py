"""Refit local functional ridge forecasts for the five future ETF ranks."""
import argparse
from pathlib import Path
import warnings

import numpy as np
import pandas as pd

from trajectories import BM, CUT, FIRST, HORIZONS, LAST, build

METHODS = ['RIDGE_STATO','RIDGE_FORMA','RIDGE_INVERSA','RIDGE_ATR']


def design(panel, reverse=False):
    curves=panel.shape.astype(float)
    if reverse:
        curves=curves[:,::-1].copy()
        curves[:,:,:2]*=-1
    # Channel-major order lets the first three paths and the fourth be ablated exactly.
    blocks=np.stack([curves[:,ix].mean(axis=1) for ix in np.array_split(np.arange(curves.shape[1]),6)],axis=2)
    return np.column_stack([panel.state,blocks.reshape(len(curves),-1)])


def run(market,cache,work,cutoff):
    panel=build(market,cache,cutoff)
    x=design(panel)
    reverse=design(panel,True)
    y=pd.DataFrame(panel.future).groupby(panel.data.date).rank(pct=True).to_numpy()
    sufficient=[]
    for _,ix in panel.groups:
        valid=ix[np.isfinite(y[ix]).all(axis=1)]
        if len(valid)>=6:
            xx,yy=x[valid],y[valid]
            sufficient.append((panel.data.k.iloc[ix[0]],xx.mean(axis=0),yy.mean(axis=0),
                               xx.T@xx/len(xx),xx.T@yy/len(xx)))
    p=0
    sx,sy=np.zeros(x.shape[1]),np.zeros(y.shape[1])
    sxx,sxy=np.zeros((len(sx),len(sx))),np.zeros((len(sx),len(sy)))
    forecasts=[]
    for date,ix in panel.groups:
        k=panel.data.k.iloc[ix[0]]
        while p<len(sufficient) and sufficient[p][0]+63<k-127:
            _,mx,my,xx,xy=sufficient[p]
            sx+=mx
            sy+=my
            sxx+=xx
            sxy+=xy
            p+=1
        if p<12 or date<FIRST:
            continue
        mu,baseline=sx/p,sy/p
        covariance=sxx/p-np.outer(mu,mu)
        rhs=sxy/p-np.outer(mu,baseline)
        scale=np.sqrt(np.maximum(covariance.diagonal(),1e-8))
        cov=covariance/np.outer(scale,scale)
        for method,d in [('RIDGE_STATO',5),('RIDGE_FORMA',23),('RIDGE_INVERSA',23),('RIDGE_ATR',29)]:
            weights=np.linalg.solve(cov[:d,:d]+.25*np.eye(d),rhs[:d]/scale[:d,None])
            query=reverse if method=='RIDGE_INVERSA' else x
            predicted=baseline+((query[ix,:d]-mu[:d])/scale[:d])@weights
            frame=panel.data.iloc[ix][['date','ticker','family','cluster','return63','vol63']].copy()
            frame['method']=method
            frame['score']=predicted[:,2]
            frame['rank_actual']=panel.rank21[ix]
            frame['n_months']=p
            for j,h in enumerate(HORIZONS):
                frame[f'rank_{h}']=predicted[:,j]
                frame[f'y{h}']=panel.future[ix,j]
            forecasts.append(frame)
    suffix='_prefix' if cutoff==CUT else ''
    pd.concat(forecasts,ignore_index=True).to_pickle(work/(market+suffix+'_ridge.pkl'))


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('market',choices=BM)
    args.add_argument('cache',type=Path)
    args.add_argument('work',type=Path)
    args.add_argument('--prefix',action='store_true')
    opt=args.parse_args()
    with warnings.catch_warnings(),np.errstate(all='ignore'):
        warnings.simplefilter('ignore',RuntimeWarning)
        run(opt.market,opt.cache,opt.work,CUT if opt.prefix else LAST)
