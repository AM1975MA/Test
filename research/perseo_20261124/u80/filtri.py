"""One-sided state estimates on U76 score percentiles or adjusted ETF closes."""
import argparse
from pathlib import Path
import sys
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'u77'))
from studio import END, START, latest, scaled_rank, scores

MARKETS = ('USA','EU','TR')
MODES = ('K_RANGO','EMA_RANGO','K_PREZZO','MOM_GREZZO')


def noise(variance, covariance):
    measurement = np.minimum(np.maximum(-covariance,0.),.495*variance)
    return variance-2*measurement, measurement


def step(obs, level, uncertainty, q, r, calibrated):
    """Update after observing this row. Missing observations reset the series."""
    prior = uncertainty + q
    denominator = prior + r
    gain = np.divide(prior, denominator, out=np.ones_like(level), where=denominator>0)
    update = np.isfinite(level) & np.isfinite(obs) & calibrated
    estimate = np.where(update,level+gain*(obs-level),obs)
    post = np.where(update,(1-gain)*prior,np.where(np.isfinite(r),r,0.))
    return estimate,post,np.where(update,gain,np.nan)


def monthly(sc):
    ranks = sc.rank(axis=1,pct=True)
    assert (np.diff(sc.index.to_period('M').asi8)==1).all()
    diff = ranks.diff()
    paired = diff.notna() & diff.shift().notna()
    x = diff.where(paired)
    y = diff.shift().where(paired)
    var = x.var(axis=1,ddof=0).where(paired.sum(axis=1)>=8)
    cov = ((x.sub(x.mean(axis=1),axis=0))*(y.sub(y.mean(axis=1),axis=0))).mean(axis=1).where(var.notna())
    # Shift both moment estimates: Q and R for this month use earlier months only.
    v = var.shift().rolling(36,min_periods=12).mean()
    c = cov.shift().rolling(36,min_periods=12).mean()
    q,r = noise(v,c)
    states=[]; emas=[]; diag=[]
    level=np.full(len(sc.columns),np.nan); uncertainty=np.zeros_like(level); ema=level.copy()
    for i,stamp in enumerate(sc.index):
        obs=ranks.loc[stamp].to_numpy()
        ready=np.isfinite(v.iloc[i]) and v.iloc[i]>0 and np.isfinite(c.iloc[i])
        level,uncertainty,gain=step(obs,level,uncertainty,q.iloc[i],r.iloc[i],ready)
        ema=np.where(np.isfinite(ema),.5*(ema+obs),obs)
        states.append(level.copy()); emas.append(ema.copy() if ready else obs.copy())
        diag.append(dict(signal=stamp,ready=ready,q=q.iloc[i],r=r.iloc[i],
                         gain=np.nanmedian(gain) if np.isfinite(gain).any() else np.nan,
                         last_noise_input=sc.index[i-1] if ready else pd.NaT))
    return (pd.DataFrame(states,index=sc.index,columns=sc.columns),
            pd.DataFrame(emas,index=sc.index,columns=sc.columns),pd.DataFrame(diag).set_index('signal'))


def daily(close):
    log=np.log(close.where(close>0))
    dx=log.diff(); lag=dx.shift()
    paired=dx.notna() & lag.notna()
    x=dx.where(paired)
    v=x.rolling(63,min_periods=50).var(ddof=0).shift(1)
    c=x.rolling(63,min_periods=50).cov(lag.where(paired),pairwise=False,ddof=0).shift(1)
    q,r=noise(v.to_numpy(),c.to_numpy())
    calibrated=np.isfinite(q)&np.isfinite(r)&(v.to_numpy()>0.)
    values=log.to_numpy(); filt=np.full_like(values,np.nan)
    level=np.full(values.shape[1],np.nan); uncertainty=np.zeros_like(level)
    for i,obs in enumerate(values):
        level,uncertainty,_=step(obs,level,uncertainty,q[i],r[i],calibrated[i])
        filt[i]=level
    usable=pd.DataFrame(calibrated,columns=log.columns,index=log.index)
    mask=usable & usable.shift(21,fill_value=False)
    filtered=pd.DataFrame(filt,index=log.index,columns=log.columns)
    return filtered.diff(21).where(mask),log.diff(21).where(mask)


def remap(native,forecast):
    """Only redistribute existing scores among supported names; native score breaks ties."""
    result=native.copy()
    supported=forecast.dropna()
    if len(supported)<8:
        return result
    idx=supported.index
    order=pd.DataFrame({'forecast':supported.round(12),'original':native[idx]}).sort_values(
        ['forecast','original'],ascending=False).index
    result.loc[order]=np.sort(native[idx].to_numpy())[::-1]
    return result


def build(market,until,source_scores=None):
    with np.load(Path('work76')/f'{market}_quotes.npz') as data:
        dates=pd.DatetimeIndex(data['dates']); use=dates<=until
        cl=pd.DataFrame(data['C'][use],index=dates[use],columns=data['names'])
    sc=(scores(market) if source_scores is None else source_scores).loc[:until]
    states,ema,diag=monthly(sc)
    trading=cl.index[cl.index>=START]
    starts=trading[~trading.to_period('M').duplicated()]
    plans=[]; members=set()
    for d in starts:
        stamp,row=latest(sc,d)
        available=row.reindex(cl.columns).where(cl.loc[:stamp].iloc[-1].gt(0)).dropna()
        best=available.nlargest(10,keep='all')
        valid=len(best)==10 and best.is_unique
        head=best.iloc[:10]
        plans.append((d,stamp,head,valid))
        members.update(head.index)
    # Daily per-ETF filters are independent. Limiting their columns only saves computation.
    price,raw=daily(cl.loc[:, sorted(members)])
    records=[]
    for d,stamp,native,valid in plans:
        assert stamp<d
        k=price.index.searchsorted(stamp,side='right')-1
        filtered=price.iloc[k].reindex(native.index)
        unfiltered=raw.iloc[k].reindex(native.index)
        mask=filtered.notna() & unfiltered.notna()
        ranked=pd.Series(scaled_rank(native),index=native.index)
        forecasts={'K_RANGO':states.loc[stamp,native.index],'EMA_RANGO':ema.loc[stamp,native.index]}
        for tag,signal in [('K_PREZZO',filtered),('MOM_GREZZO',unfiltered)]:
            v=signal[mask]
            f=pd.Series(np.nan,index=native.index)
            if len(v)>=8:
                f.loc[v.index]=ranked[v.index]+.25*(scaled_rank(v)-.5)
            forecasts[tag]=f
        for tag,forecast in forecasts.items():
            ready=valid and (bool(diag.at[stamp,'ready']) if tag in MODES[:2] else mask.sum()>=8)
            applied=remap(native,forecast) if ready else native
            assert np.array_equal(np.sort(native),np.sort(applied))
            for t in native.index:
                records.append(dict(day=d,signal=stamp,ticker=t,mode=tag,native=native[t],
                                    applied=applied[t],forecast=forecast[t],ready=ready))
    return pd.DataFrame(records),diag.reset_index()


def save(table,path):
    table.to_csv(path,index=False,float_format='%.17g',compression={'method':'gzip','mtime':0} if path.suffix=='.gz' else None)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=MARKETS)
    p.add_argument('--until',type=pd.Timestamp,default=END)
    p.add_argument('--out',type=Path,default=Path('work80/full'))
    args=p.parse_args()
    output=args.out/args.market
    output.mkdir(parents=True,exist_ok=True)
    pred,diag=build(args.market,args.until)
    save(pred,output/'PUNTEGGI.csv.gz');save(diag,output/'PARAMETRI.csv')
