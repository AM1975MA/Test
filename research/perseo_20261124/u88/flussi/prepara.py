"""Aggrega archivi State Street e depositi N-PORT pubblici scaricati nella directory cache."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
import argparse, json, warnings
import pandas as pd
from openpyxl import load_workbook

def issuer_one(path):
    book = load_workbook(BytesIO(path.read_bytes()), read_only=True, data_only=True)
    records = book.active.values
    for row in records:
        if row[0] == 'Date':
            break
    else:
        return []
    entries = []
    for row in records:
        if len(row) >= 4 and isinstance(row[1], (float, int)) and isinstance(row[2], (float, int)) and isinstance(row[3], (float, int)):
            entries.append(row[:4])
    book.close()
    if not entries:
        return []
    d = pd.DataFrame(entries, columns=['date','nav','shares','aum'])
    d['date'] = pd.to_datetime(d.date, format='%d-%b-%Y', errors='coerce')
    return monthly(d,path.stem)

def monthly(d,key):
    d = d.dropna().sort_values('date').drop_duplicates('date',keep=False)
    d = d[d.date.between('2019-09-01','2026-11-13')].copy()
    prev = d.shift()
    ratio = d.shares / prev.shares
    nav_ratio = d.nav / prev.nav
    # A likely reciprocal rescaling, not real creation/redemption activity.
    split = ((ratio > 1.45) | (ratio < 0.69)) & ((ratio * nav_ratio - 1).abs() < .15) & ((nav_ratio - 1).abs() > .23)
    ok = d[['nav','shares','aum']].gt(0).all(axis=1)
    parity = (d.nav*d.shares/d.aum - 1).abs() < .03
    d['bad'] = split | ~ok | ~parity | ~parity.shift(fill_value=False) | (d.date.diff().dt.days > 6)
    d['flow'] = (d.shares - prev.shares) * prev.nav
    d['initial'] = prev.aum
    d['start'] = prev.date
    if d.empty:
        return []
    blocks=d.groupby(d.date.dt.to_period('M')).agg(
        first=('start','first'),last=('date','last'),initial=('initial','first'),
        flow=('flow','sum'),bad=('bad','any'),n=('date','size'))
    end=blocks.index.to_timestamp(how='end').normalize()
    prior=(blocks.index-1).to_timestamp(how='end').normalize()
    good=(~blocks.bad & (blocks.n>=17) & (blocks['first'].dt.to_period('M')==blocks.index-1)
          & ((blocks['first']-prior).dt.days>=-5) & ((end-blocks['last']).dt.days<=4))
    return [(key,str(m),r.initial,r.flow,r['last'].date().isoformat()) for m,r in blocks[good].iterrows()]

def ishares_one(meta):
    key,label,ccy,link,digest=meta.read_text().split('\t')
    raw=pd.read_csv(meta.with_suffix('.csv.gz'),parse_dates=['date'])
    return monthly(raw,key),(key,label if key.startswith('US-TICKER-') else None,ccy,link,digest)

def ishares(cache):
    with ProcessPoolExecutor(4) as ex:
        data=list(ex.map(ishares_one,sorted((cache/'ish_raw').glob('*.meta')),chunksize=8))
    groups=[row for block,_ in data for row in block]
    records=[meta for _,meta in data]
    d=pd.DataFrame(groups,columns=['isin','month','assets','flow','end'])
    # Multiple official site entries may publish an identical share class.
    duplicated=d[d.duplicated(['isin','month'],keep=False)]
    if not duplicated.empty and (duplicated.groupby(['isin','month'])[['assets','flow']].nunique()>1).any().any():
        raise ValueError('Share class with conflicting series')
    d.drop_duplicates(['isin','month']).to_csv(cache/'ish_months.csv',index=False)
    pd.DataFrame(records,columns=['isin','ticker','ccy','url','sha256']).drop_duplicates('isin').to_csv(cache/'ish_meta.csv',index=False)

def nport(cache):
    tick=json.loads((cache/'Tick').read_text())
    ids=pd.DataFrame(tick['data'],columns=tick['fields'])
    ids=ids[ids.groupby('seriesId')['classId'].transform('nunique')==1][['seriesId','symbol','classId']].drop_duplicates()
    out=[]
    for folder in sorted((cache/'sec').glob('*')):
        sub=pd.read_csv(folder/'SUBMISSION.tsv',sep='\t',usecols=['ACCESSION_NUMBER','SUB_TYPE','REPORT_DATE','FILING_DATE'])
        fund=pd.read_csv(folder/'FUND_REPORTED_INFO.tsv',sep='\t',usecols=['ACCESSION_NUMBER','SERIES_ID','NET_ASSETS','SALES_FLOW_MON1','REINVESTMENT_FLOW_MON1','REDEMPTION_FLOW_MON1'])
        classes=pd.read_csv(folder/'MONTHLY_TOTAL_RETURN.tsv',sep='\t',usecols=['ACCESSION_NUMBER','CLASS_ID']).drop_duplicates()
        one=classes[classes.groupby('ACCESSION_NUMBER')['CLASS_ID'].transform('nunique')==1]
        mapped=fund.merge(one,on='ACCESSION_NUMBER').merge(ids,left_on=['SERIES_ID','CLASS_ID'],right_on=['seriesId','classId'])
        out.append(mapped.merge(sub))
    r=pd.concat(out,ignore_index=True)
    r=r[r.SUB_TYPE.isin(['NPORT-P','NPORT-P/A'])].copy()
    r['filed']=pd.to_datetime(r.FILING_DATE,format='%d-%b-%Y')
    r['end']=pd.to_datetime(r.REPORT_DATE,format='%d-%b-%Y').dt.to_period('M')
    r['month']=r.end-2
    r['flow']=r.SALES_FLOW_MON1 + r.REINVESTMENT_FLOW_MON1.fillna(0) - r.REDEMPTION_FLOW_MON1.abs()
    # First public release only, applied separately to the numerator and denominator.
    orig=r.sort_values(['filed','ACCESSION_NUMBER']).drop_duplicates(['SERIES_ID','end'])
    start=orig[['SERIES_ID','end','NET_ASSETS','filed']].copy()
    start['month']=start.end+1
    data=orig.merge(start.drop(columns='end'),on=['SERIES_ID','month'],suffixes=('','_start'))
    data['available']=data[['filed','filed_start']].max(axis=1)
    return data[data.NET_ASSETS_start.gt(0)&data.flow.notna()][['symbol','month','NET_ASSETS_start','flow','available','ACCESSION_NUMBER']]

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    parser.add_argument('--ishares-only',action='store_true')
    args=parser.parse_args()
    if args.ishares_only:
        ishares(args.cache)
        raise SystemExit(0)
    warnings.filterwarnings('ignore',category=UserWarning,module='openpyxl')
    with ProcessPoolExecutor(4) as ex:
        rows=[row for block in ex.map(issuer_one,sorted((args.cache/'hist').glob('*.xlsx'))) for row in block]
    pd.DataFrame(rows,columns=['isin','month','assets','flow','end']).to_csv(args.cache/'issuer.csv',index=False)
    nport(args.cache).to_csv(args.cache/'sec_flows.csv.gz',index=False)
