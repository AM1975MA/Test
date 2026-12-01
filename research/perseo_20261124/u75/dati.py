"""Segnali alla rotazione da prezzi precedenti e coppie U44 archiviate."""
import argparse
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0,str(PROJECT/'u74'))
from coppia import closes
from studio import JULY, MARKETS, curves, read
from verifica_tr import prices
from conferma import annotated

BM={'USA':'SPY','EU':'SXR8.DE','TR':'IE00B5BMR087'}
FEATURES=['relative_z','log_ratio','residual_corr']


def write(frame, filename):
    codec={'method':'gzip','mtime':0} if filename.endswith('.gz') else None
    frame.to_csv(HERE/filename,index=False,float_format='%.14g',compression=codec)


def benchmark_opens(data, market, dates):
    tr=market=='TR'
    symbol=BM[market]
    archive='PERSEO_U19_DATI_COMPLETI.zip' if tr else 'PERSEO_U19_CODICE_RISULTATI.zip'
    ending='TR1846_OHLCV.npz' if tr else ('USA149' if market=='USA' else 'EU165')+'_ORIGINAL_STATE.npz'
    with ZipFile(next(data.rglob(archive))) as z:
        path,=[n for n in z.namelist() if n.endswith('/'+ending)]
        with np.load(BytesIO(z.read(path))) as h:
            idx=list(h['names' if tr else 'tickers']).index(symbol)
            old=pd.Series(h['O'][:,idx],index=pd.DatetimeIndex(h['dates']))
            if tr or market=='EU':
                mask='open_observed' if tr else 'observed'
                old=old.where(h[mask][:,idx])
            else:
                raw,=[n for n in z.namelist() if n.endswith('/USA_OPEN.pkl')]
                observed=pd.read_pickle(z.open(raw))[symbol]
                old=old.where(observed.reindex(old.index).notna())
    if market in ('EU','TR'):
        mapping=read(PROJECT/'u59/results/RACCORDO_ISIN.csv.gz').set_index('isin')
        with ZipFile(next(data.rglob('OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip'))) as z:
            tail=prices(z,BM['TR'],mapping.at[BM['TR'],'symbol']).open
        overlap=(old/tail.reindex(old.index)).dropna().tail(10)
        scale=overlap.median()
        assert len(overlap)>=5 and (overlap/scale-1).abs().max()<1e-4
        new=tail*scale
    else:
        with ZipFile(next(data.rglob('OLC100_20261112_SOURCE_FINAL.zip'))) as z:
            raw=read(z.open('quotes/USA_SPY.csv'),parse_dates=['date']).set_index('date')
        with ZipFile(next(data.rglob('OLC100_CAPTURE_RECHECK_20261112.zip'))) as z:
            overlap=read(z.open('overlap/USA_SPY.csv'),parse_dates=['date']).set_index('date')
        ratio=(old.reindex(overlap.index)/overlap.adj_open).dropna()
        scale=ratio.median()
        assert len(ratio)>=5 and (ratio/scale-1).abs().max()<1e-4
        new=raw.adj_open.where(raw.Volume.gt(0))*scale
        # The archive ends on 12 November; Morningstar US ARCX and FinanceCharts
        # report the same unadjusted 13 November auction quote (USD).
        assert raw.index[-1]==pd.Timestamp('2026-11-12') and abs(raw.Close.iloc[-1]-757.12)<.02
        new.loc['2026-11-13']=760.07 * (raw.adj_open/raw.Open).iloc[-1]*scale
    return pd.concat([old,new[new.index>JULY]]).reindex(dates)


def measure(close, row, market):
    hist=close.loc[close.index<row.date]
    past=hist.loc[hist.index.to_period('M')<row.date.to_period('M'),BM[market]]
    endings=past.groupby(past.index.to_period('M')).tail(1).tail(10)
    broad=np.nan
    if len(endings)==10 and endings.notna().all():
        broad=float(endings.iloc[-1]/endings.mean()-1)
    out=dict(known=hist.index[-1],broad_trend=broad,relative=np.nan,vol_ratio=np.nan,
             residual_corr=np.nan,relative_z=np.nan,log_ratio=np.nan)
    if pd.isna(row.a):
        return out
    # Distinct internal column names also cover occasions where a selected ETF is the benchmark.
    p=hist[[row.a,row.b,BM[market]]].tail(127).copy()
    p.columns=['first','second','index']
    returns=p.pct_change(fill_method=None)
    pair=returns[['first','second']].mean(axis=1,skipna=False)
    recent=pair.tail(21).dropna()
    long=pair.tail(126).dropna()
    if len(recent)>=17 and len(long)>=100 and min(recent.std(),long.std())>0:
        out['vol_ratio']=recent.std()/long.std()
        out['log_ratio']=np.log(out['vol_ratio'])
    if len(p)>=22 and p.iloc[[ -22,-1]].notna().all().all():
        perf=p.iloc[-1]/p.iloc[-22]-1
        out['relative']=perf[['first','second']].mean()-perf['index']
        if len(recent)>=17 and recent.std()>0:
            out['relative_z']=out['relative']/(recent.std()*np.sqrt(21))
    joined=returns.tail(63).dropna()
    if len(joined)>=50 and joined['index'].std()>1e-10:
        X=np.stack([np.ones(len(joined)),joined['index']],axis=1)
        Y=joined[['first','second']].to_numpy()
        res=Y-X@np.linalg.lstsq(X,Y,rcond=None)[0]
        if res.std(axis=0).min()>1e-10:
            out['residual_corr']=np.corrcoef(res.T)[0,1]
    return out


def train(signals, monthly):
    result=[]
    for bps,f in signals.groupby('bps'):
        labeled=f.merge(monthly[monthly.bps==bps],on=['market','date','bps'],how='left')
        complete=labeled[labeled['corr'].ge(.8)].dropna(subset=FEATURES+['y','end'])
        for row in f.itertuples():
            # Excluding the calendar date of the signal also removes inter-market timezone overlap.
            eligible=complete[(complete.market!=row.market) & (complete.end<row.known)]
            groups=eligible.date.dt.to_period('M')
            num=groups.nunique()
            pred=np.nan
            if row.corr>=.8 and num>=12 and eligible.market.nunique()==2 and np.isfinite([getattr(row,k) for k in FEATURES]).all():
                X=np.column_stack([np.ones(len(eligible)),eligible[FEATURES].clip(-2,2)])
                weights=1/groups.map(groups.value_counts()).to_numpy()
                y=eligible.y.to_numpy()
                coeff=np.linalg.solve(X.T@(weights[:,None]*X)+8*np.eye(X.shape[1]),X.T@(weights*y))
                pred=np.r_[1.,np.clip([getattr(row,k) for k in FEATURES],-2,2)]@coeff
            result.append(dict(bps=bps,market=row.market,date=row.date,known=row.known,
                training_months=num,training_rows=len(eligible),latest_training_end=eligible.end.max(),
                train_markets='|'.join(sorted(eligible.market.unique())),estimate=pred))
    return pd.DataFrame(result)


def build(data):
    navs=curves()
    old=read(PROJECT/'u74/COPPIA_SEGNALI.csv',parse_dates=['date','known'])
    signals=[];bench=[];labels=[]
    for market in MARKETS:
        f=old[old.market==market]
        names=sorted(set(f.a.dropna())|set(f.b.dropna())|{BM[market]})
        nav=navs[market,15]
        close=closes(data,market,names,nav)
        cache={}
        for row in f.itertuples():
            key=(row.date,str(row.a),str(row.b))
            if key not in cache:
                cache[key]=measure(close,row,market)
                # Independent future perturbation at recorded rotations.
                if row.date.month in (1,7,10):
                    prefix=close.loc[:row.known]
                    observed=measure(prefix,row,market)
                    for k,v in observed.items():
                        if k=='known':
                            assert v==cache[key][k]
                        else:
                            np.testing.assert_allclose(v,cache[key][k],equal_nan=True)
            out=cache[key]
            assert out['known']==row.known<row.date
            signals.append(dict(market=market,bps=row.bps,date=row.date,a=row.a,b=row.b,corr=row.corr,**out))
        op=benchmark_opens(data,market,nav.index)
        bench.append(op.rename('open').rename_axis('date').reset_index().assign(market=market,ticker=BM[market]))
        for fee,group in f.groupby('bps'):
            nav=navs[market,fee]
            dates=group.date.sort_values().tolist()
            for left,right in zip(dates,dates[1:]):
                r=nav.at[right]/nav.at[left]-1
                labels.append(dict(market=market,date=left,bps=fee,end=right,y=np.log1p(r/2)-np.log1p(r)))
    signals=pd.DataFrame(signals);labels=pd.DataFrame(labels)
    fits=train(signals,labels)
    # A shock to labels whose exit has not yet occurred must not affect prior fits.
    cutoff=pd.Timestamp('2025-07-01')
    perturbed=labels.copy();perturbed.loc[perturbed.end>=cutoff,'y']+=3
    check=train(signals[signals.known<cutoff],perturbed)
    expected=fits[fits.known<cutoff]
    np.testing.assert_allclose(check.estimate,expected.estimate,equal_nan=True)
    signals=signals.merge(fits.drop(columns='known'),on=['market','date','bps'],validate='one_to_one')
    signals=annotated(PROJECT,data,signals,read)
    write(signals,'SEGNALI.csv');write(pd.concat(bench),'BENCHMARK.csv.gz')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('inputs',type=Path)
    build(p.parse_args().inputs)
