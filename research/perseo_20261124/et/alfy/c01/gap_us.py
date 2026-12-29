from ingest import *
from online import fetch
from urllib.parse import quote
def gettargets():
    names=pd.read_parquet(B/'USA_series.parquet')
    a=pl.read_parquet(B/'us_sources.parquet',columns=['date','symbol','src','dup','close']).filter((~pl.col('dup'))&(pl.col('close')>0)).to_pandas()
    a=a[a.symbol.map(names.source)==a.src]
    d=sessions('XNYS')
    q=a.pivot(index='date',columns='symbol',values='close').reindex(d)
    present=q.notna()
    gap=(~present)&present.cummax()&present.iloc[::-1].cummax().iloc[::-1]
    sel=gap[gap.index>='2026-01-29']
    # Select only which observations to request. Neither their later presence nor absence is a signal.
    i,j=np.where(sel)
    t=pd.DataFrame({'date':sel.index[i],'key':sel.columns[j]})
    t.to_csv(P/'gaps_us.csv',index=False)
    print('targets',t.shape,flush=True)
    symbols=sorted(k for k in set(t.key) if re.fullmatch('[A-Z0-9.]+',k))
    days=list(t.date.dt.strftime('%Y-%m-%d').unique())
    prefix='https://www.dolthub.com/api/v1alpha1/post-no-preference/stocks/master?q='
    batches={}
    for dt in ['2026-09-21','2026-09-22']:
        for j in range(0,len(symbols),115):
            keys="','".join(symbols[j:j+115])
            query="SELECT * FROM ohlcv WHERE date='"+dt+"' AND act_symbol IN ('"+keys+"')"
            batches['gap_'+dt+'_'+str(j)]=prefix+quote(query)
    for dt in sorted(set(days)-{'2026-09-22','2026-09-21'}):
        keys="','".join(sorted(set(t[t.date==dt].key)&set(symbols)))
        query="SELECT * FROM ohlcv WHERE date='"+dt+"' AND act_symbol IN ('"+keys+"')"
        batches['gap_'+dt+'_0']=prefix+quote(query)
    fetch(batches,'us_gap_queries',4)
if __name__=='__main__':gettargets()
