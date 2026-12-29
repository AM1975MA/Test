"""US expansion. No merging price segments across providers or repeated tickers."""
import zipfile,io,hashlib
import pandas as pd
import numpy as np
from raw import P,root,archive,START,END,FIELDS
from src.gates import require
def read_zip(key):
    f=root/(key+'.zip')
    with f.open('rb') as g:
        assert hashlib.file_digest(g,'sha256').hexdigest()==(P.parent/'results'/(key+'.sha256')).read_text().split()[0]
    return zipfile.ZipFile(f)
def build():
    require()
    h=pd.read_parquet(P/'sec_reports.parquet')
    sec=h.loc[h.FUND_TICKER_SYMBOL.ne('')].groupby('FUND_TICKER_SYMBOL').SERIES_ID.nunique()
    ref=set(sec.index)
    n=pd.read_csv(root/'nasdaq',sep='|')
    o=pd.read_csv(root/'other',sep='|')
    live=set(n.loc[(n.ETF=='Y')&(n['Test Issue']=='N'),'Symbol'])|set(o.loc[(o.ETF=='Y')&(o['Test Issue']=='N'),'ACT Symbol'])
    w=pd.read_csv(archive('Perseo_W17').open('W17/privato/universo.csv'))
    legacy=set(w.loc[w.market=='USA','ticker'])
    cache=archive('Perseo_EQ17')
    codes=pd.read_csv(root/'etf2021',compression='zip')
    names=set(codes.loc[(codes.quote_type=='ETF')&(codes.region=='US')&(codes.currency=='USD')&codes.exchange_code.isin(['NGM','BTS','PCX']),'fund_symbol'])
    candidates=legacy|names|ref|live
    rows=[]
    def add(a,sym,src):
        a=a.rename(columns=str.lower).rename(columns={'adj close':'adj','adj_close':'adj'})
        a=a.loc[(a.index>=START)&(a.index<=END),FIELDS+['adj']].astype(float)
        if not len(a):return
        a['symbol']=sym
        a['src']=src
        rows.append(a)
    for k in ['us_prices','us_old']:
        z=read_zip(k)
        for t in sorted(candidates):
            fn=f'stocks_us/1d/{t}.csv' if k=='us_prices' else f'Daily/Daily/{t}.parquet'
            if fn not in z.NameToInfo:continue
            if k=='us_prices':
                a=pd.read_csv(z.open(fn))
                a.index=pd.to_datetime(a.Datetime.str[:10],format='%Y-%m-%d')
            else:
                a=pd.read_parquet(io.BytesIO(z.read(fn)))
                a.index=pd.to_datetime(a.index).tz_localize(None)
            add(a,t,k)
    for t in sorted(legacy):
        a=pd.read_csv(cache.open('cache/yahoo/'+t+'.csv.gz'),compression='gzip',parse_dates=['date'],index_col='date')
        add(a,t,'YFcache')
    old=pd.read_csv(root/'etf2021prices',compression='zip',parse_dates=['price_date'])
    old=old[old.fund_symbol.isin(names)&old.price_date.between(START,END)]
    old=old.rename(columns={'fund_symbol':'symbol','adj_close':'adj'}).set_index('price_date')
    old['src']='US2021'
    rows.append(old)
    df=pd.concat(rows)
    df.index.name='date'
    df=df.reset_index()
    df['dup']=df.duplicated(['date','symbol','src'],keep=False)
    df.to_parquet(P/'us_sources.parquet',index=False,compression='zstd')
    pool=pd.DataFrame(index=pd.Index(sorted(candidates),name='symbol'))
    pool['listed_now']=pool.index.isin(live)
    pool['archive_2021']=pool.index.isin(names)
    pool['SEC_series_count']=sec.reindex(pool.index,fill_value=0)
    pool['price_files']=df.groupby('symbol').src.nunique().reindex(pool.index,fill_value=0)
    pool.to_parquet(P/'us_symbols.parquet')
    print(df.groupby('src').agg({'date':['min','max'],'symbol':'nunique','dup':'sum'}))
if __name__=='__main__':build()
