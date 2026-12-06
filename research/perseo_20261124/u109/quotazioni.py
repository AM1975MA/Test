"""Ripristino delle barre dei due ETF aggiunti da U91 con doppio riscontro."""
import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
HEADERS={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36',
         'Accept':'application/json, text/plain, */*'}
START='2016-01-01'
END='2026-11-13'


def download(url):
    with urlopen(Request(url,headers=HEADERS),timeout=30) as resp:
        return json.load(resp)


def public_bars(symbol,work):
    start=int(pd.Timestamp(START,tz='UTC').timestamp())
    stop=int((pd.Timestamp(END,tz='UTC')+pd.Timedelta(days=1)).timestamp())
    sources={'yahoo':f'https://query2.finance.yahoo.com/v8/finance/chart/{symbol}?period1={start}&period2={stop}&interval=1d&events=div%2Csplits',
        'stockanalysis10':f'https://api.stockanalysis.com/api/symbol/e/{symbol}/history?range=10Y',
        'stockanalysis_chart':f'https://api.stockanalysis.com/api/symbol/e/{symbol}/history?type=chart&range=10Y'}
    for provider,url in sources.items():
        path=work/f'{symbol}_{provider}.json'
        if not path.exists():
            path.write_text(json.dumps(download(url),separators=(',',':')))
    raw=json.loads((work/f'{symbol}_yahoo.json').read_text())['chart']['result'][0]
    assert raw['meta']['symbol']==symbol and raw['meta']['currency']=='USD'
    idx=pd.to_datetime(raw['timestamp'],unit='s',utc=True).tz_convert('America/New_York').tz_localize(None).normalize()
    y=pd.DataFrame(raw['indicators']['quote'][0],index=idx).sort_index().dropna()
    y['adjusted_close']=raw['indicators']['adjclose'][0]['adjclose'] if len(y)==len(idx) else pd.Series(raw['indicators']['adjclose'][0]['adjclose'],index=idx).reindex(y.index)
    extra=json.loads((work/f'{symbol}_stockanalysis10.json').read_text())['data']
    s=pd.DataFrame(extra).rename(columns=dict(t='date',o='open',h='high',l='low',c='close',v='volume',a='adjusted_close'))
    s.index=pd.to_datetime(s.date)
    s=s.sort_index()
    c=json.loads((work/f'{symbol}_stockanalysis_chart.json').read_text())['data']
    c=pd.DataFrame(c,columns=['t','close'])
    c.index=pd.to_datetime(c.t,unit='ms',utc=True).dt.tz_localize(None).dt.normalize()
    return y.loc[START:END],s.loc[START:END],c.close.sort_index().loc[START:END]


def repair(cache,work,output):
    output.mkdir(parents=True,exist_ok=True)
    for name in ['EU','TR']:
        path=output/(name+'.npz')
        if not path.exists():path.symlink_to((cache/(name+'.npz')).resolve())
    with np.load(cache/'USA.npz') as data:
        z={k:data[k] for k in data.files}
    ids=pd.Index(z['names']);dates=pd.DatetimeIndex(z['dates'])
    fields=['open','high','low','close','volume']
    audit=[];consolidated=[]
    for symbol in ['XSD','KIE']:
        y,s,check_close=public_bars(symbol,work)
        j=ids.get_loc(symbol)
        old=pd.DataFrame({k:z[k][:,j] for k in fields},index=dates)
        shared=y.index.intersection(s.index)
        assert len(shared)>1100
        all_close=pd.concat([y.close.rename('yf'),check_close.rename('cross')],axis=1).dropna()
        assert len(all_close)>2600
        close_diff=abs(all_close.yf/all_close.cross-1)
        if close_diff.quantile(.99)>.011:raise ValueError((symbol,close_diff.describe()))
        both=y.loc[shared,fields[:4]].div(s.loc[shared,fields[:4]]).sub(1).abs()
        if both.quantile(.99).max()>.011:raise ValueError((symbol,both.quantile(.99)))
        assert (y[fields]>0).all().all() and (y.high+.011>=y[['open','close']].max(axis=1)).all() and (y.low-.011<=y[['open','close']].min(axis=1)).all()
        # U91 used split-adjusted execution quotes without dividend credits for these lines.
        # Preserve that convention for a clean data-only ablation. Keep existing open/close quotes.
        matched=old[['open','close']].dropna().join(y[['open','close']],lsuffix='_archive',rsuffix='_vendor',how='inner')
        gap=pd.concat([(matched[k+'_vendor']/matched[k+'_archive']-1).abs().rename(k) for k in ['open','close']],axis=1)
        if gap.quantile(.95).max()>.015:raise ValueError((symbol,gap.describe()))
        mass=[]
        for f in sorted(work.glob(symbol+'_20*.csv')):
            b=pd.read_csv(f)
            b.index=pd.to_datetime(b.t,unit='ms',utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None).dt.normalize()
            mass.append(b.rename(columns=dict(o='open',h='high',l='low',c='close',v='volume'))[fields])
        primary=pd.concat(mass).sort_index() if mass else pd.DataFrame(columns=fields)
        if len(primary):
            assert primary.index.is_unique
        # Yahoo supplies the complete bars. Massive's independent overlap is an audit.
        mass_diff=(primary[fields[:4]]/y[fields[:4]]-1).abs().dropna() if len(primary) else None
        if mass_diff is not None and len(mass_diff):
            assert mass_diff.quantile(.99).max()<.011
        src=y[fields].reindex(dates).loc[:END].astype(float)
        for k in fields:
            orig=old[k].copy()
            filled=orig.combine_first(src[k]).reindex(dates)
            z[k][:,j]=filled.to_numpy()
        audit.append(dict(ticker=symbol,archive_open=int(old.open.count()),archive_low=int(old.low.count()),
          valid_open=int(np.isfinite(z['open'][:,j]).sum()),valid_low=int(np.isfinite(z['low'][:,j]).sum()),
          yahoo=len(y),stockanalysis=len(s),shared=len(shared),start=y.index.min(),end=y.index.max(),
          max_p99_ohlc_diff=both.quantile(.99).max(),old_overlap=len(matched),p95_archive_difference=gap.quantile(.95).max(),
          massive_sessions=len(primary),close_pairs=len(all_close),close_p99=close_diff.quantile(.99)))
        finished=pd.DataFrame({k:z[k][:,j] for k in fields},index=dates).dropna(how='all')
        assert (finished.high+.011>=finished[['open','close']].max(axis=1)).all()
        assert (finished.low-.011<=finished[['open','close']].min(axis=1)).all()
        consolidated.append(finished.rename_axis('date').reset_index().assign(ticker=symbol))
    pd.concat(consolidated,ignore_index=True).to_csv(HERE/'risultati/barre_usa_verificate.csv.gz',index=False,
        compression={'method':'gzip','mtime':0},float_format='%.17g')
    np.savez_compressed(output/'USA.npz',**z)
    pd.DataFrame(audit).to_csv(HERE/'risultati/qualita_barre.csv',index=False)


def restore(cache,output):
    output.mkdir(parents=True,exist_ok=True)
    for name in ['EU','TR']:
        path=output/(name+'.npz')
        if not path.exists():path.symlink_to((cache/(name+'.npz')).resolve())
    bars=pd.read_csv(HERE/'risultati/barre_usa_verificate.csv.gz',parse_dates=['date'],float_precision='round_trip')
    with np.load(cache/'USA.npz') as data:
        z={k:data[k] for k in data.files}
    calendar=pd.DatetimeIndex(z['dates'])
    for symbol,group in bars.groupby('ticker'):
        j=pd.Index(z['names']).get_loc(symbol)
        g=group.set_index('date').reindex(calendar)
        for k in ('open','high','low','close','volume'):z[k][:,j]=g[k].to_numpy()
    np.savez_compressed(output/'USA.npz',**z)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for key in ['cache','work','output']:a.add_argument(key,type=Path)
    a.add_argument('--snapshot',action='store_true')
    p=a.parse_args()
    if p.snapshot:restore(p.cache,p.output)
    else:repair(p.cache,p.work,p.output)
