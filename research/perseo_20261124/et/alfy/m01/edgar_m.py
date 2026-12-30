"""Check one fund's raw EDGAR documents against the bulk download. Does not backdate data."""
from pathlib import Path
import urllib.request,xml.etree.ElementTree as ET,json,hashlib,time,csv,gzip
from decimal import Decimal
C=Path('cache');P=Path('private');R=Path('results')
def fetch(url,p):
 if not p.exists():
  time.sleep(.8)
  r=urllib.request.Request(url,headers={'User-Agent':'ETF research project, fund data analysis'})
  with urllib.request.urlopen(r,timeout=30) as f:d=f.read()
  p.write_bytes(d)
 return p.read_bytes()
def run():
 base='https://data.sec.gov/submissions/'
 a=json.loads(fetch(base+'CIK0001100663.json',C/'data.sec.gov_submissions'))
 records=[a['filings']['recent']]
 for d in a['filings']['files']:
  if d['filingTo']>='2020':records.append(json.loads(fetch(base+d['name'],C/d['name'])))
 filings={}
 for z in records:
  for i,key in enumerate(z['accessionNumber']):
   if z['form'][i]=='NPORT-P':
    filings[key]=[z[n][i] for n in ('filingDate','acceptanceDateTime','reportDate')]
 # Take the earliest bulk filing in each calendar year for IVV. Exclude amendments.
 ids=[]
 for src in sorted((C/'nport').glob('*FUND_REPORTED_INFO.gz')):
  with gzip.open(src,'rt',encoding='utf-8',errors='replace') as f:
   for row in csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE):
    if row['SERIES_ID']=='S000004310':ids.append(row)
 out=[]
 for year in range(2020,2027):
  pool=[r for r in ids if r['ACCESSION_NUMBER'] in filings and filings[r['ACCESSION_NUMBER']][0].startswith(str(year))]
  if not pool:continue
  r=min(pool,key=lambda r:filings[r['ACCESSION_NUMBER']][0])
  key=r['ACCESSION_NUMBER'];filed,at,report=filings[key]
  url='https://www.sec.gov/Archives/edgar/data/1100663/'+key.replace('-','')+'/primary_doc.xml'
  rec=dict(year=year,filed=filed,accepted=at,period=report,url=url,hash='',match=False,status='')
  try:
   doc=fetch(url,C/(key+'.xml'));rec['hash']=hashlib.sha256(doc).hexdigest()
   z=ET.fromstring(doc)
   series=z.findtext('.//{*}genInfo/{*}seriesId')
   checks=[series==r['SERIES_ID'],z.findtext('.//{*}genInfo/{*}repPdDate')==report,Decimal(z.findtext('.//{*}netAssets'))==Decimal(r['NET_ASSETS'])]
   for i in [1,2,3]:
    fl=z.find('.//{*}mon'+str(i)+'Flow')
    for s in ['sales','redemption']:
     checks.append(Decimal(fl.attrib[s])==Decimal(r[s.upper()+'_FLOW_MON'+str(i)]))
   rec.update(match=all(checks),status=str(sum(checks))+'/9')
  except Exception as e:rec['status']=str(e)[:100]
  out.append(rec);print(year,rec['status'],flush=True)
 with open(R/'edgar_pilot.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=out[0].keys());w.writeheader();w.writerows(out)
if __name__=='__main__':run()
