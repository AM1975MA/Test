"""Download dei dati privati dalla revisione indicata, senza credenziali."""
from pathlib import Path
import pandas as pd, numpy as np, json, concurrent.futures, threading, time, httpx, sys, re, hashlib
P=Path('tmpstock'); folder=P/'raw';folder.mkdir(parents=True,exist_ok=True)
revision="b1680c9e2540e90de106283894267a7f75d870fb"
src="https://huggingface.co/datasets/AmirTrader/YahooFinance/resolve/"+revision+"/data/daily/"
def pool():
 a=pd.read_csv(P/'iwv.csv',skiprows=9)
 f=json.load(open(P/'meta.json'));assert f['sha']==revision
 sy=set(x['rfilename'].split('/')[-1][:-8] for x in f['siblings'] if x['rfilename'].startswith('data/daily/'))
 a=a.loc[(a['Asset Class']=='Equity')&(a.Location=='United States')&(a.Sector!='Other')&(a.Currency=='USD'),['Ticker','Sector','Name']].drop_duplicates('Ticker').copy()
 a.Ticker=a.Ticker.str.replace('.','-',regex=False)
 a=a[a.Ticker.isin(sy)&a.Ticker.str.fullmatch('[A-Z-]{1,6}')].copy()
 a['ordine']=a.Ticker.map(lambda x:hashlib.sha256(('Perseo-equity-01-'+x).encode()).hexdigest())
 return a.sort_values(['ordine']).groupby('Sector').head(165).reset_index(drop=True)
def download(t):
 dest=folder/(t+'.parquet')
 if dest.exists():return True
 url=src+t+'.parquet'
 for j in range(3):
  try:
   r=cl.get(url)
   if r.status_code==429:
    time.sleep(float(r.headers.get('retry-after',30)));continue
   if r.status_code==404:return False
   r.raise_for_status()
   assert r.content[:4]==r.content[-4:]==b'PAR1'
   dest.write_bytes(r.content)
   return True
  except Exception as e:
   if j==2: print('Errore',t,str(e)[:105],flush=True)
   time.sleep((j+1)*1.5)
 return False
if __name__=='__main__':
 tick=list(pool().Ticker) if len(sys.argv)==1 else sys.argv[1:]
 print(len(tick),flush=True)
 with httpx.Client(timeout=45,follow_redirects=True,limits=httpx.Limits(max_keepalive_connections=24,max_connections=24)) as cl, concurrent.futures.ThreadPoolExecutor(20) as ex:
  results=[ex.submit(download,t) for t in tick]
  n=0
  for i,r in enumerate(concurrent.futures.as_completed(results),1):
   n+=r.result()
   if i%50==0 or i==len(tick):print(i,n,flush=True)
