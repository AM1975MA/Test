from common_k import *
from confirm_k import confirm
import time,urllib.request as req,urllib.parse as par,concurrent.futures as cf
folder=C/'quarter';folder.mkdir(exist_ok=True,parents=True)
def get(sym):
 url='https://query2.finance.yahoo.com/v8/finance/chart/'+par.quote(sym,safe='')+'?period1=1797292800&period2=1797897600&interval=15m&events=div%2Csplits'
 p=folder/(sym+'.json')
 for j in range(3):
  try:
   if not p.exists():
    time.sleep(.25)
    with req.urlopen(req.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=23) as f:q=f.read()
    obj=json.loads(q)['chart']['result'][0]
    assert obj['meta']['symbol'].upper()==sym.upper() and obj['meta']['currency']=='EUR' and obj['meta']['exchangeName']=='GER'
    p.write_bytes(q)
   return [sym,url,digest(p),'ok']
  except Exception as e:err=str(e)[:87];time.sleep(2**j)
 return [sym,url,None,err]
def download():
 confirm()
 x=pd.read_parquet(P/'EU_source.parquet')
 rows=[]
 with cf.ThreadPoolExecutor(5) as pool:
  for i,q in enumerate(pool.map(get,x[x.state=='ok'].symbol)):
   rows.append(q)
   if i%50==0:print(i,sum(r[-1]=='ok' for r in rows),flush=True)
 pd.DataFrame(rows,columns=['symbol','url','sha256','state']).to_csv(P/'quarter_manifest.csv',index=False)
if __name__=='__main__':download()
