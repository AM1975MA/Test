"""Convert reference sources, preserving local sessions and native units."""
from pathlib import Path
import numpy as np,pandas as pd,polars as pl
import zipfile,gzip,io,re,hashlib,sys,json
from raw import archive,require,START,DAY,END,sessions
P=Path('private')
B=Path('../b01/private')
W=P/'web'
R=Path('results')
def ft():
    m=pd.read_parquet(B/'chart_meta.parquet')
    m=m[m.src.eq('OLC')&m.key.isin(pd.read_parquet(B/'EU_series.parquet').index)]
    assert m.key.is_unique and m.symbol.is_unique
    z=archive('Perseo_EQ17')
    rows=[];log=[]
    for r in m.itertuples():
        if not r.symbol.endswith('.DE'):continue
        code=r.symbol[:-3]
        f='cache/ft/'+code
        if f+'.txt' not in z.NameToInfo or f+'_full.csv.gz' not in z.NameToInfo:continue
        title=z.read(f+'.txt').decode(errors='replace')
        if code+':GER:EUR' not in title:continue
        data=gzip.decompress(z.read(f+'_full.csv.gz'))
        x=pl.read_csv(data,schema_overrides={'date':pl.String,**{k:pl.Float64 for k in 'ohlcv'}})
        x=x.filter(pl.col('date').is_between(pl.lit(START),pl.lit(END))&~pl.col('date').is_duplicated()).with_columns(
          pl.col('date').str.to_date(),pl.lit(r.key).alias('key'))
        rows.append(x)
        log.append([r.key,r.symbol,hashlib.sha256(data).hexdigest(),x.height,title])
    s=pl.concat(rows).rename(dict(o='open',h='high',l='low',c='close',v='volume'))
    s.write_parquet(P/'ft.parquet',compression='zstd')
    pd.DataFrame(log,columns=['key','symbol','sha256','bars','name']).to_parquet(P/'ft_meta.parquet')
    print('FT',len(log),s.height,flush=True)
def bins():
    z=zipfile.ZipFile(W/'fullx')
    groups=[]
    for k in z.namelist():
        if z.getinfo(k).file_size<155:continue
        x=pl.read_csv(z.read(k),infer_schema=False).filter((pl.col('Currency')=='EUR')&(pl.col('SecurityType')=='ETF')).select(
            'ISIN','Mnemonic','Date','Time',pl.col('StartPrice','MaxPrice','MinPrice','EndPrice','TradedVolume','NumberOfTrades').cast(pl.Float64,strict=False))
        if x.height:groups.append(x)
    s=pl.concat(groups).sort('ISIN','Date','Time')
    keys=['ISIN','Mnemonic','Date']
    duplicate=s.select(pl.struct([*keys,'Time']).is_duplicated().sum()).item()
    if duplicate:s=s.filter(~pl.struct([*keys,'Time']).is_duplicated())
    y=s.group_by(keys,maintain_order=True).agg(pl.col('StartPrice').first().alias('open'),
          pl.col('MaxPrice').max().alias('high'),pl.col('MinPrice').min().alias('low'),
          pl.col('EndPrice').last().alias('close'),pl.col('TradedVolume').sum().alias('volume'),
          pl.col('Time').min().alias('start_time'),pl.col('Time').max().alias('end_time'),pl.len().alias('bins')).rename(
          {'ISIN':'key','Date':'date','Mnemonic':'symbol'}).with_columns(pl.col('date').str.to_date(),(pl.col('symbol')+'.DE').alias('symbol'))
    y.write_parquet(P/'bins.parquet')
    print('XETR',s.shape,duplicate,y.shape,y['date'].n_unique(),y['key'].n_unique(),flush=True)
def us():
    z=zipfile.ZipFile(W/'us500')
    series=[]
    for f in z.namelist():
        if not f.endswith('.csv'):continue
        a=pl.read_csv(z.read(f),infer_schema=False)
        if 'Adj Close' not in a.columns:continue
        x=a.select(pl.lit(Path(f).stem).alias('symbol'),pl.col('Date').str.to_date().alias('date'),*[
           pl.col(k).cast(pl.Float64,strict=False).alias('adj' if k=='Adj Close' else k.lower()) for k in ['Open','High','Low','Close','Volume','Adj Close']])
        series.append(x)
    u=pl.concat(series).filter(pl.col('date')>=pd.Timestamp(START).date())
    u.write_parquet(P/'us500.parquet')
    print('US500',u.shape,u['symbol'].n_unique(),u['date'].max(),flush=True)
if __name__=='__main__':
    require()
    for k in sys.argv[1:]:dict(ft=ft,bins=bins,us=us)[k]()
