"""Sequential Kalman regression in information form, using matured monthly labels only."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from filtri import scores, save, scaled_rank, remap, END, MARKETS
from studio import residual

DISCOUNTS={'DLM':2**(-1/24),'DLM_STATICO':1.}


def run(market,folder,until,output):
    frame=pd.read_csv(folder/market/'PUNTEGGI.csv.gz',parse_dates=['day','signal'],float_precision='round_trip')
    frame=frame[frame.day<=until]
    ranks=scores(market).loc[:until].rank(axis=1,pct=True)
    with np.load(Path('work76')/f'{market}_quotes.npz') as data:
        dates=pd.DatetimeIndex(data['dates'])
        use=dates<=until
        op=pd.DataFrame(data['O'][use],index=dates[use],columns=data['names'])
    days=sorted(frame.day.unique())
    info={m:np.eye(2) for m in DISCOUNTS}
    rhs={m:np.zeros(2) for m in DISCOUNTS}
    bank=[]; learned=0; last=None
    records=[]; parameters=[]
    for i,day in enumerate(days):
        g=frame[frame.day==day]
        observed=g[g['mode']=='K_RANGO'].set_index('ticker')
        prices=g[g['mode']=='K_PREZZO'].set_index('ticker').reindex(observed.index)
        native=observed.native
        stamp=observed.signal.iloc[0]
        assert stamp<day
        base=pd.Series(scaled_rank(native),index=native.index)
        usable=(prices.forecast.notna() & observed.forecast.notna()
                & observed.ready & prices.ready)
        ids=native.index[usable]
        design=None
        if len(ids)>=8:
            shock=ranks.loc[stamp,ids]-observed.loc[ids,'forecast']
            trend=4*(prices.loc[ids,'forecast']-base[ids])
            design=residual(np.column_stack([scaled_rank(shock),trend]),base[ids].to_numpy())
        known=[item for item in bank if item[0]<stamp]
        bank=[item for item in bank if item[0]>=stamp]
        for mode,discount in DISCOUNTS.items():
            info[mode]*=discount
            rhs[mode]*=discount
            for mature,xx,xy in known:
                info[mode]+=xx;rhs[mode]+=xy
        if known:
            learned+=len(known)
            last=known[-1][0]
        for mode in DISCOUNTS:
            co=np.linalg.solve(info[mode],rhs[mode])
            forecast=pd.Series(np.nan,index=native.index)
            ready=design is not None and learned>=24
            if ready:
                pred=design@co
                forecast.loc[ids]=base[ids]+.25*(scaled_rank(pred)-.5)
            applied=remap(native,forecast) if ready else native
            records.extend(dict(day=day,signal=stamp,ticker=t,mode=mode,native=native[t],applied=applied[t],
                                forecast=forecast[t],ready=ready) for t in native.index)
            parameters.append(dict(day=day,signal=stamp,mode=mode,learned=learned,last_maturity=last,
                                   beta_shock=co[0],beta_trend=co[1],ready=ready))
        # Outcomes enter a sealed pending buffer; the strict maturity test above is the only release.
        if design is not None and i+1<len(days):
            mature=days[i+1]
            y=op.loc[mature,ids]/op.loc[day,ids]-1
            keep=y.notna() & np.isfinite(y)
            if keep.sum()>=8:
                b=base[ids][keep].to_numpy()
                x=residual(design[keep.to_numpy()],b)
                target=residual(scaled_rank(y[keep]),b)
                bank.append((mature,x.T@x/len(b),x.T@target/len(b)))
    output=(output/market)
    output.mkdir(parents=True,exist_ok=True)
    save(pd.DataFrame(records),output/'PUNTEGGI.csv.gz')
    save(pd.DataFrame(parameters),output/'PARAMETRI.csv')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=MARKETS)
    p.add_argument('--until',type=pd.Timestamp,default=END)
    p.add_argument('--scores',type=Path,default=Path('work80/full'))
    p.add_argument('--out',type=Path,default=Path('work80/dlm'))
    a=p.parse_args()
    run(a.market,a.scores,a.until,a.out)
