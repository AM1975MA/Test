"""Ex-post source comparison only, independent of eligibility and forecasts."""
from common_k import *
from confirm_k import confirm
import urllib.parse,urllib.request,concurrent.futures as cf,time
def pull(job):
 name,sql=job
 url='https://www.dolthub.com/api/v1alpha1/post-no-preference/stocks/master?q='+urllib.parse.quote(sql,safe='')
 p=C/(name+'.json');err=''
 for j in range(2):
  try:
   if not p.exists():
    with urllib.request.urlopen(url,timeout=45) as r:b=r.read()
    q=json.loads(b);assert q['query_execution_status']=='Success' and len(q['rows'])<1000
    p.write_bytes(b)
   q=json.loads(p.read_bytes());assert q['sql_query']==sql
   print(name,len(q['rows']),flush=True)
   return name,len(q['rows']),digest(p),url,'ok'
  except Exception as e:err=str(e)[:75];time.sleep(2)
 return name,0,None,url,err
def run():
 confirm()
 a=pd.read_parquet(P/'cohort.parquet')
 sy=a[a.market=='USA'].symbol.tolist()
 tasks=[]
 for i in range(0,len(sy),120):
  syms=','.join("'"+k+"'" for k in sy[i:i+120])
  tasks.append(('pay'+str(i),f"SELECT * FROM dividend WHERE ex_date BETWEEN '2026-11-03' AND '2026-12-29' AND act_symbol IN ({syms})"))
  tasks.append(('px'+str(i),f"SELECT * FROM ohlcv WHERE date IN ('2026-11-10','2026-11-17','2026-11-24','2026-12-02','2026-12-09','2026-12-10','2026-12-16','2026-12-23') AND act_symbol IN ({syms})"))
 tasks.append(('mature',"SELECT * FROM ohlcv WHERE date BETWEEN '2026-10-19' AND '2026-12-29' AND act_symbol IN ('BSCQ','BSJQ','BSMQ','IBTG','XRPI')"))
 with cf.ThreadPoolExecutor(4) as pool:out=list(pool.map(pull,tasks))
 pd.DataFrame(out,columns=['key','n','sha','url','status']).to_csv(P/'other_source.csv',index=False)
def retry():
 q=pd.read_csv(P/'other_source.csv');tasks=[]
 for key,url in q[q.status!='ok'][['key','url']].to_numpy():
  s=urllib.parse.unquote(url.split('?q=')[1])
  a,t=s.split('act_symbol IN (');u=t[:-1].split(',')
  step=30 if key.startswith('px') else 1
  for i in range(0,len(u),step):
   tasks.append((key+'x'+str(i),a+'act_symbol IN ('+','.join(u[i:i+step])+')'))
 with cf.ThreadPoolExecutor(4) as pool:out=list(pool.map(pull,tasks))
 pd.DataFrame(out,columns=['key','n','sha','url','status']).to_csv(P/'other_source_retry.csv',index=False)
if __name__=='__main__':run();retry()
