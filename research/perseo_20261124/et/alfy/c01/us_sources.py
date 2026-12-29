from ingest import *
import subprocess
def source():
    require()
    with (W/'panel.csv').open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==pd.read_csv(R/'US_price_source.csv').sha256[0]
    universe=pd.read_parquet(B/'USA_series.parquet').index
    f=pd.read_csv(W/'symfile',dtype={'act_symbol':str})
    valid=f.loc[f.is_etf.eq(1)&f.is_test_issue.eq(0),'act_symbol'].dropna()
    h=pd.read_parquet(B/'sec_reports.parquet')
    sec=set(h.FUND_TICKER_SYMBOL)-{''}
    use=set(universe)|sec|set(valid)
    raw=pl.scan_csv(W/'panel.csv',infer_schema_length=0).filter(
         (pl.col('date')>=START)&pl.col('act_symbol').is_in(sorted(use))).select(
         pl.col('act_symbol').alias('key'),pl.col('date').str.to_date(),
         pl.col('open','high','low','close','volume').cast(pl.Float64,strict=False))
    raw.sink_parquet(P/'us_pricing.parquet',compression='zstd')
    q=pl.scan_parquet(P/'us_pricing.parquet')
    keys=q.select(pl.col('key').unique()).collect()['key'].to_list()
    print('prices',q.select(pl.len()).collect().item(),len(keys),len(set(keys)&set(universe)),flush=True)
def events():
    frames=[]
    for year,file in zip(range(2020,2026),['us2020','us2021','us2022','at1','2024i','at3']):
        data=subprocess.check_output(['pdftotext','-layout',str(W/file),'-']).decode()
        pat=r'^\s*([A-Z0-9]{1,6})\s+(.+?)\s+(\d+/\d+/\d+)\s+(\d+/\d+/\d+)\s+(\d+/\d+/\d+)\s+\$?\s*(\d+\.\d+)'
        rows=[m.groups() for row in data.splitlines() if (m:=re.search(pat,row))]
        a=pd.DataFrame(rows,columns=['key','product','record','date','pay','amount'])
        a['date']=pd.to_datetime(a.date,format='%m/%d/%y' if year==2020 else '%m/%d/%Y',errors='coerce')
        a.amount=a.amount.astype(float)
        print(year,len(a),a.date.isna().sum(),a.key.nunique(),flush=True)
        a['source']='iShares'
        frames.append(a)
    q=pd.read_excel(W/'ssgax',engine='openpyxl')
    q.columns=['product','key','cusip','date','record','pay','cash','short','long','frequency']
    q['date']=pd.to_datetime(q.date,format='mixed',errors='coerce')
    q['amount']=q[['cash','short','long']].astype(float).sum(axis=1,min_count=1)
    q['source']='StateStreet'
    df=pd.concat(frames+[q],ignore_index=True)
    df=df[df.date.between(START,END)&df.amount.gt(0)]
    gross=df[['key','date','amount','source','product']].copy()
    gross['duplicate']=gross.duplicated(['key','date'],keep=False)
    gross.to_parquet(P/'issuer.parquet',index=False)
    print(gross.groupby('source').agg(funds=('key','nunique'),distributions=('amount','count'),duplicates=('duplicate','sum')))
if __name__=='__main__':source();events()
