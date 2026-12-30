"""Inventory and reconcile the official archives. No market returns or model outputs."""
from pathlib import Path
import numpy as np,pandas as pd,gzip,csv,hashlib,zipfile,json,io
from email.utils import parsedate_to_datetime
I=Path('../i01')
C=Path('cache/nport');P=Path('private');R=Path('results')
def sha(b):return hashlib.sha256(b).hexdigest()
def dayafter(x):
 return pd.Timestamp(parsedate_to_datetime(x)).tz_convert('UTC').tz_localize(None).normalize()+pd.Timedelta(days=1)
def date(x):return pd.to_datetime(x,format='%d-%b-%Y',errors='coerce')
def parse(data,cols):
 return pd.read_csv(io.BytesIO(data),sep='\t',dtype=str,keep_default_na=False,quoting=csv.QUOTE_NONE,encoding_errors='replace',usecols=cols)
def census():
 raw=pd.read_parquet(I/'private/sec_reports.parquet')
 files=pd.read_csv('../b01/results/ncen.csv')
 logs=[]
 for f in files.itertuples():
  body=(I/'cache'/f.name).read_bytes()
  assert sha(body)==f.sha256
  z=zipfile.ZipFile(io.BytesIO(body))
  frame=parse(z.read('SUBMISSION.tsv'),['ACCESSION_NUMBER','FILING_DATE'])
  frame['version']=dayafter(f.modified);frame['src']=f.name
  logs.append(frame)
 rs=pd.concat(logs,ignore_index=True)
 rs.FILING_DATE=date(rs.FILING_DATE)
 ref=raw.merge(rs,on=['ACCESSION_NUMBER','FILING_DATE'],how='left',validate='m:1')
 assert ref.version.notna().all()
 ref['avail']=ref[['version','usable_after']].max(axis=1)
 ref=ref.rename(columns={'FUND_TICKER_SYMBOL':'asset','SERIES_ID':'series','FILING_DATE':'filed'})
 ref['leveraged']=ref.IS_MULTI_INVERSE_INDEX.str.upper().isin(['Y','TRUE','1'])
 ref=ref[ref.asset.ne('')].copy()
 ref=ref.sort_values(['avail','filed','series','asset'])
 ref.to_parquet(P/'identities.parquet',index=False)
 files.to_csv(R/'ncen.csv',index=False)
 return ref
def reports():
 frames=[];log=[]
 sales=['SALES_FLOW_MON'+str(i) for i in [1,2,3]]
 red=['REDEMPTION_FLOW_MON'+str(i) for i in [1,2,3]]
 for f in sorted(C.glob('*.json')):
  d=json.loads(f.read_text());key=d['file']
  def rd(name,cols):
   data=gzip.decompress((C/(key+name+'.gz')).read_bytes())
   assert sha(data)==d[name]
   return parse(data,cols)
  a=rd('SUBMISSION',['ACCESSION_NUMBER','FILING_DATE','SUB_TYPE','REPORT_DATE','IS_LAST_FILING'])
  b=rd('FUND_REPORTED_INFO',['ACCESSION_NUMBER','SERIES_ID','NET_ASSETS']+sales+red)
  u=b.merge(a,on='ACCESSION_NUMBER',validate='1:1')
  u.columns=[c.lower() for c in u.columns]
  u=u.rename(columns={'series_id':'series','accession_number':'accession','filing_date':'filed','report_date':'period','net_assets':'nav'})
  u['filed']=date(u.filed);u['period']=date(u.period)
  u['version']=dayafter(d['modified'])
  u['avail']=pd.concat([u.version,u.filed+pd.Timedelta(days=1)],axis=1).max(axis=1)
  u['quarter']=key
  cols=[s.lower() for s in sales+red]
  for k in cols+['nav']:u[k]=pd.to_numeric(u[k],errors='coerce')
  u['sales']=u[cols[:3]].sum(1,min_count=3)
  u['redemptions']=u[cols[3:]].sum(1,min_count=3)
  u['delay']=(u.avail-u.period).dt.days
  u['valid']=u.series.str.fullmatch('S[0-9]{9}')&u.sub_type.isin(['NPORT-P','NPORT-P/A'])&(u.period<=u.filed)&(u.nav>0)&u[cols].ge(0).all(axis=1)&~u.is_last_filing.eq('Y')
  u['issuance']=u.sales/u.nav.where(u.nav>0)
  u['redemption']=u.redemptions/u.nav.where(u.nav>0)
  u['net_flow']=u.issuance-u.redemption
  u['valid']&=np.isfinite(u.net_flow)
  log.append({**d,'n_rows':len(u),'version_next':u.version.min(),'valid':u.valid.sum(),'delay_median':u.delay.median(),'timely':(u.valid&u.delay.between(1,210)).sum(),'negative_inputs':u[cols].lt(0).any(axis=1).sum()})
  frames.append(u[u.series.str.fullmatch('S[0-9]{9}')].copy())
 pd.DataFrame(log).to_csv(R/'nport.csv',index=False)
 return pd.concat(frames,ignore_index=True)
def main():
 a=census();b=reports()
 assert len(b)>0
 bf=b[b.series.isin(a.series)].copy()
 bf.to_parquet(P/'nport.parquet',index=False,compression='zstd')
 # Descriptive only. Membership here includes all ETFs ever identified. Signal must match again at t.
 out=dict(ncen_files=len(pd.read_csv(R/'ncen.csv')),nport_files=len(pd.read_csv(R/'nport.csv')),reported_rows=len(b),etf_possible=len(bf),etf_series=bf.series.nunique(),identities=len(a),identity_ambiguous=int(a.groupby('asset').series.nunique().gt(1).sum()),first_version=str(b.avail.min().date()),last_version=str(b.avail.max().date()),negative_rows=int(pd.read_csv(R/'nport.csv').negative_inputs.sum()),n_amendments=int(bf.sub_type.eq('NPORT-P/A').sum()))
 print(out,flush=True)
 ok=bf[bf.valid&bf.delay.between(1,210)]
 out.update(timely_etf_rows=len(ok),timely_etf_series=ok.series.nunique(),delay_median=float(ok.delay.median()),earliest_eligible=str(ok.avail.min().date()),latest_eligible=str(ok.avail.max().date()))
 (R/'inventory.json').write_text(json.dumps(out,indent=2)+'\n')
 print(out,flush=True)
if __name__=='__main__':main()
