"""Historically dated ETF reports and termination months with filing dates."""
import csv,zipfile,io,json
from pathlib import Path
import pandas as pd
root=Path("cache")
def census():return [f.name for f in root.glob("*ncen*.zip")]

def load(z,name,cols):
    return pd.read_csv(z.open(name+'.tsv'),sep='\t',dtype=str,keep_default_na=False,
                       usecols=cols.split(),quoting=csv.QUOTE_NONE,encoding_errors='replace')
def main():
    holdings=[];removed=[]
    for f in sorted(census()):
        z=zipfile.ZipFile(root/f)
        a=load(z,'SUBMISSION','ACCESSION_NUMBER FILING_DATE REPORT_ENDING_PERIOD SUBMISSION_TYPE')
        b=load(z,'FUND_REPORTED_INFO','ACCESSION_NUMBER FUND_ID FUND_NAME SERIES_ID IS_ETF IS_MULTI_INVERSE_INDEX')
        s=load(z,'SECURITY_EXCHANGE','FUND_ID FUND_EXCHANGE FUND_TICKER_SYMBOL')
        c=load(z,'TERMINATED_ORGANIZATION','ACCESSION_NUMBER SERIES_ID SERIES_NAME TERMINATION_DATE')
        for k in ['FILING_DATE','REPORT_ENDING_PERIOD']:
            a[k]=pd.to_datetime(a[k],format='%d-%b-%Y',errors='coerce')
        assert a.FILING_DATE.notna().all()
        b=b[b.IS_ETF.isin(['Y','true','1']) & b.SERIES_ID.str.fullmatch('S[0-9]{9}')]
        b=b.merge(s,on='FUND_ID',how='left').merge(a,on='ACCESSION_NUMBER',validate='m:1')
        c=c[c.SERIES_ID.str.fullmatch('S[0-9]{9}')].merge(a,on='ACCESSION_NUMBER',validate='m:1')
        holdings.append(b)
        removed.append(c)
    h=pd.concat(holdings,ignore_index=True).sort_values(['FILING_DATE','ACCESSION_NUMBER'])
    h=h[h.FILING_DATE.le('2026-11-02')].copy()
    h['FUND_TICKER_SYMBOL']=h.FUND_TICKER_SYMBOL.fillna('').str.strip().str.upper()
    h['usable_after']=h.FILING_DATE+pd.Timedelta(days=1)
    h.to_parquet('private/sec_reports.parquet',index=False)
    first=h.groupby('SERIES_ID').FILING_DATE.min().rename('first_filing_in_sample')
    c=pd.concat(removed,ignore_index=True).merge(first,on='SERIES_ID',how='inner')
    c=c[c.FILING_DATE.ge(c.first_filing_in_sample)&c.FILING_DATE.le('2026-11-02')].copy()
    c['month']=pd.to_datetime(c.TERMINATION_DATE,format='%m/%Y',errors='coerce')
    c.to_parquet('private/sec_terminations.parquet',index=False)
    y=h[h.FUND_TICKER_SYMBOL.ne('')].copy()
    by=y.groupby('FUND_TICKER_SYMBOL').SERIES_ID.nunique()
    m=first.groupby(first.dt.year).size().rename('first_reports')
    k=c[c.month.notna()].groupby('SERIES_ID').FILING_DATE.min()
    pd.concat([m,k.groupby(k.dt.year).size().rename('termination_reports')],axis=1).fillna(0).astype(int).to_csv('results/sec_years.csv')
    info=dict(files=len(holdings),first=str(h.FILING_DATE.min().date()),last=str(h.FILING_DATE.max().date()),
      series=len(first),ticker_values=len(by),tickers_multiple_ids=int((by>1).sum()),
      series_with_leverage_flag=int(h[h.IS_MULTI_INVERSE_INDEX.isin(['Y','true','1'])].SERIES_ID.nunique()),
      reported_terminated=len(k),reported_terminated_since_2020=int(c[c.month.ge('2020-01-01')].SERIES_ID.nunique()))
    Path('results/sec.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info)
if __name__=='__main__':main()
