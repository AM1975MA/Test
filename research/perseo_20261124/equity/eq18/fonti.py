from pathlib import Path
import pandas as pd,numpy as np,requests,json,concurrent.futures as cf
T=Path('tmp18');F=T/'fonti';F.mkdir(exist_ok=True,parents=True)
x=pd.read_csv('tmp17/conflitti.csv').query("tipo=='da verificare'").drop_duplicates(['symbol','data'])
cat=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('symbol')
sym=x.symbol.value_counts().loc[lambda a:a>2].index.tolist()
sources={s+'.json':f'https://www.justetf.com/api/etfs/{cat.at[s,"isin"]}/performance-chart?locale=en&currency=EUR&valuesType=MARKET_VALUE&reduceData=false&includeDividends=false&dateFrom=2019-01-01&dateTo=2026-11-02' for s in sym}
for t in ['MD4X.F','EMNE.F','EMNE.L','EMNE.MI','MD4X.MI','EMNE.SW','EMNE.AS','MD4X.PA','EMNE.PA','MD4X.L']:
 sources[t+'.json']=f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=1072915200&period2=1794528000&interval=1d&events=div,splits'
def get(k):
 try:
  p=F/k
  if p.exists():return
  r=requests.get(sources[k],headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'},timeout=25);r.raise_for_status()
  d=r.json()
  if 'chart' in d:
   z=d['chart']['result'][0];print(k,z['meta'].get('longName'),z['meta']['currency'])
  else:print(k,len(d['series']))
  p.write_bytes(r.content)
 except Exception as e: print(k,str(e)[:54])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(get,sources))
