"""Download public reference files only, no personal data. Results are source snapshots."""
import concurrent.futures,urllib.request,hashlib,time,csv
from pathlib import Path
root=Path(__file__).resolve().parent/'private/source'
root.mkdir(exist_ok=True,parents=True)
urls=dict(sec='https://www.sec.gov/data-research/sec-markets-data/form-n-cen-data-sets',
secmf='https://www.sec.gov/files/company_tickers_mf.json',
nasdaq='https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt',
other='https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt',
tr='https://assets.traderepublic.com/assets/files/IT/Instrument_Universe_IT_en.pdf',
trarc='https://web.archive.org/cdx/search/cdx?url=assets.traderepublic.com/assets/files/IT/Instrument_Universe_IT_en.pdf&output=json&filter=statuscode:200&collapse=digest',
esma='https://registers.esma.europa.eu/solr/esma_registers_firds_files/select?q=*:*&rows=3&wt=json',
yahoo='https://query2.finance.yahoo.com/v8/finance/chart/SPY?period1=1546300800&period2=1793664000&interval=1d&events=div%2Csplits&includeAdjustedClose=true',
stooq='https://stooq.com/q/d/l/?s=spy.us&i=d',
etf='https://www.cboe.com/us/equities/market_statistics/listed_symbols/csv/')
def get(pair):
 name,url=pair
 try:
  with urllib.request.urlopen(url,timeout=25) as f:
   data=f.read()
   result=[name,url,f.status,len(data),hashlib.sha256(data).hexdigest(),f.headers.get('Last-Modified','')]
   (root/name).write_bytes(data)
 except Exception as e:result=[name,url,str(e)[:100],0,'','']
 print(name,result[2:4],flush=True)
 return result
def download(d,name,workers=3):
 with concurrent.futures.ThreadPoolExecutor(workers) as pool:
  rows=list(pool.map(get,d.items()))
 with open('results/'+name+'.csv','w') as f:
  w=csv.writer(f);w.writerow(['name','url','status','bytes','sha256','modified']);w.writerows(rows)
if __name__=='__main__': download(urls,'web')
