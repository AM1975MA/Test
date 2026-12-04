"""Exploratory same-endpoint comparison of fresh highs and retracements."""
import argparse
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
from evaluate import save, interval, VERIFY
from trajectories import BM, FIRST, LAST, HERE, build


def run(market,cache,out):
    p=build(market,cache,LAST)
    retrace=1-p.prices[:,-1]/p.prices.max(axis=1)
    pairs=[]
    for date,ix in p.groups:
        if date<FIRST:
            continue
        r=p.data.return63.to_numpy()[ix]
        vol=p.data.vol63.to_numpy()[ix]
        dd=retrace[ix]
        i,j=np.triu_indices(len(ix),1)
        valid=(abs(r[i]-r[j])<=.01)&(np.maximum(vol[i],vol[j])<=1.1*np.minimum(vol[i],vol[j]))
        valid &= abs(dd[i]-dd[j])>=.03
        i,j=i[valid],j[valid]
        order=np.argsort(-abs(dd[i]-dd[j]),kind='stable')
        used=set()
        for row in order:
            a,b=ix[i[row]],ix[j[row]]
            if a in used or b in used:
                continue
            used.update([a,b])
            if retrace[a]<retrace[b]:
                a,b=b,a
            pairs.append(dict(market=market,date=date,retraced=p.data.ticker.iloc[a],near_peak=p.data.ticker.iloc[b],
                past_return_gap=p.data.return63.iloc[a]-p.data.return63.iloc[b],
                vol_ratio=p.data.vol63.iloc[a]/p.data.vol63.iloc[b],retrace_gap=retrace[a]-retrace[b],
                next_retraced=p.future[a,2],next_near_peak=p.future[b,2]))
    matched=pd.DataFrame(pairs)
    save(matched,out/('coppie_ritracciamento_'+market+'.csv.gz'))
    data=matched.dropna(subset=['next_retraced','next_near_peak']).copy()
    data['gap']=data.next_retraced-data.next_near_peak
    data['win']=data.gap>0
    rows=[]
    for phase,start in [('completo',FIRST),('verifica',VERIFY)]:
        sub=data[data.date>=start]
        by_date=sub.groupby('date')[['gap','win','past_return_gap','vol_ratio','retrace_gap']].mean()
        lo,hi=interval(by_date.gap)
        rows.append(dict(phase=phase,market=market,n=len(sub),months=len(by_date),
                         **by_date.mean().to_dict(),lower=lo,upper=hi))
    save(pd.DataFrame(rows),out/('ritracciamento_'+market+'.csv'))


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('market',choices=BM)
    args.add_argument('cache',type=Path)
    args.add_argument('--out',type=Path,default=HERE/'results')
    opt=args.parse_args()
    with warnings.catch_warnings(),np.errstate(all='ignore'):
        warnings.simplefilter('ignore',RuntimeWarning)
        run(opt.market,opt.cache,opt.out)
