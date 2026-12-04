"""First crossing, maximum drawdown and trough date from individual analog continuations."""
from pathlib import Path
import argparse
import warnings
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from trajectories import BM, CUT, FIRST, LAST, HERE, METHODS, build, match
from evaluate import VERIFY, save, interval


def events(market,cache,work,out):
    panel=build(market,cache,LAST)
    with np.load(cache/(market+'.npz')) as bars:
        opening=bars['open'][:len(panel.calendar)]
        syms=pd.Index(bars['names']).get_indexer(panel.data.ticker)
    future=np.full((len(syms),22),np.nan)
    k=panel.data.k.to_numpy()
    resolved=k+21<len(opening)
    future[resolved]=opening[k[resolved,None]+np.arange(22),syms[resolved,None]]
    future/=future[:,0,None].copy()
    level=.75*panel.data.vol63.to_numpy()*np.sqrt(21/252)
    up=future[:,1:]>=1+level[:,None]
    down=future[:,1:]<=1-level[:,None]
    first_up=np.where(up.any(axis=1),up.argmax(axis=1),99)
    first_down=np.where(down.any(axis=1),down.argmax(axis=1),99)
    outcome=np.where(first_up<first_down,1,np.where(first_down<first_up,2,0))
    complete=np.isfinite(future).all(axis=1)
    target=np.column_stack([np.eye(3)[outcome],
                            (future/np.maximum.accumulate(future,axis=1)-1).min(axis=1),
                            np.where(np.isfinite(future),future,np.inf).argmin(axis=1)]).astype(float)
    target[~complete]=np.nan
    archive=[]
    for _,ix in panel.groups:
        valid=ix[np.isfinite(panel.future[ix]).all(axis=1)]
        if len(valid)>=6:
            archive.append((k[ix[0]],cKDTree(panel.state[valid]),valid))
    months=[]
    examples=[]
    exp=pd.read_csv(work/'analoghi_eu.csv') if market=='EU' else pd.DataFrame()
    for date,ix in panel.groups:
        if date<FIRST or not complete[ix].any():
            continue
        training=[(tree,ids) for t,tree,ids in archive if t+63<k[ix[0]]-127]
        if len(training)<12:
            continue
        neighbors=match(panel,ix,training)
        use=complete[ix].copy()
        for ids in neighbors.values():
            use &= (complete[ids].sum(axis=1)>=8)
        if not use.any():
            continue
        obs=target[ix[use]]
        for method,ids in neighbors.items():
            hist=target[ids[use]]
            pred=np.column_stack([np.nanmean(hist[:,:,:3],axis=1),np.nanmedian(hist[:,:,3:],axis=1)])
            np.testing.assert_allclose(pred[:,:3].sum(axis=1),1)
            months.append(dict(date=date,method=method,market=market,n=len(pred),eligible=len(ix),
                n_observed=complete[ix].sum(),brier=np.mean(np.sum((obs[:,:3]-pred[:,:3])**2,axis=1)),
                accuracy=np.mean(obs[:,:3].argmax(axis=1)==pred[:,:3].argmax(axis=1)),
                mae_drawdown=np.abs(pred[:,3]-obs[:,3]).mean(),mae_trough=np.abs(pred[:,4]-obs[:,4]).mean()))
            if market=='EU' and date==pd.Timestamp(exp.date.iloc[0]) and method=='FORMA':
                names=panel.data.ticker.to_numpy()[ix[use]]
                for i in np.flatnonzero(np.isin(names,exp.ticker)):
                    examples.append(dict(ticker=names[i],date=date,barrier=level[ix[use][i]],p_none=pred[i,0],
                        p_upper=pred[i,1],p_lower=pred[i,2],actual=['nessuna','superiore','inferiore'][obs[i,:3].argmax()],
                        drawdown_est=pred[i,3],drawdown_actual=obs[i,3],trough_est=pred[i,4],trough_actual=obs[i,4]))
    data=pd.DataFrame(months)
    save(data,out/('eventi_mesi_'+market+'.csv.gz'))
    if examples:
        save(pd.DataFrame(examples),out/'eventi_esempio_eu.csv')
    rows=[]
    for phase,start in [('completo',FIRST),('verifica',VERIFY)]:
        period=data[data.date>=start]
        pivot=period.pivot(index='date',columns='method',values='brier')
        for method,g in period.groupby('method'):
            delta=pivot[method]-pivot['STATO']
            lo,hi=interval(delta)
            rows.append(dict(phase=phase,market=market,method=method,n_months=len(g),n_etf_months=g.n.sum(),
                n_observed=g.n_observed.sum(),eligible=g.eligible.sum(),**g[['brier','accuracy','mae_drawdown','mae_trough']].mean().to_dict(),
                delta_brier=delta.mean(),lower=lo,upper=hi))
    save(pd.DataFrame(rows),out/('eventi_'+market+'.csv'))


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('market',choices=BM)
    args.add_argument('cache',type=Path)
    args.add_argument('work',type=Path)
    args.add_argument('--out',type=Path,default=HERE/'results')
    opt=args.parse_args()
    with warnings.catch_warnings(),np.errstate(all='ignore'):
        warnings.simplefilter('ignore',RuntimeWarning)
        events(opt.market,opt.cache,opt.work,opt.out)
