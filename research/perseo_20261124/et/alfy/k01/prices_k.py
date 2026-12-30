"""Retrieve a closed cohort for evaluation beyond J, without inspecting future returns."""
from pathlib import Path
import pandas as pd,numpy as np,hashlib,time,json,urllib.request,urllib.parse,urllib.error
from concurrent.futures import ThreadPoolExecutor
P=Path('private');C=Path('cache/bars')
C.mkdir(exist_ok=True,parents=True)
cut=pd.Timestamp('2026-11-02')
def cohort():
 rows=[]
 for m in ['USA','EU']:
  d=np.load('../i01/cache/rebuild/'+m+'_daily.npz')
  assert pd.Timestamp(d['dates'][-1])==cut
  q=pd.DataFrame({'asset':d['names'],'ready':d['ready'][-1],'stress':d['stress'][-1]})
  q=q[q.ready].copy()
  q['market']=m
  if m=='USA':
   risk=json.load(open('../j01/results/gate01J.json'))['additional_quarantine_USA']
   q=q[~q.asset.isin(risk+['FRAK','BTF','WBND','FFR'])].copy()
   q['symbol']=q.asset.str.replace('.','-',regex=False)
   q['tr']=False
  else:
   x=pd.read_parquet('../g01/private/db.parquet')
   x=x[x.period_end+pd.Timedelta(days=32)<=cut]
   x=x[x.period_end==x.period_end.max()]
   assert x.period_end.max()>=pd.Timestamp('2026-09-01')
   x=x[~x.conflict&x.currency.eq('EUR')]
   x=x[~x.key.duplicated(keep=False)]
   q['symbol']=q.asset.map(x.set_index('key').ticker.str.strip())+'.DE'
   q.loc[q.symbol.duplicated(keep=False),'symbol']=None
   a=pd.read_parquet('../d01/private/XETRA_research_D.parquet',columns=['date','isin','tr'])
   a=a[pd.to_datetime(a.date)==cut]
   q['tr']=q.asset.isin(a.loc[a.tr.eq(True),'isin'])
  rows.append(q)
 out=pd.concat(rows,ignore_index=True)
 print(out.groupby('market')[['ready','stress','tr']].sum(),out.symbol.isna().sum(),flush=True)
 assert not out.dropna(subset=['symbol']).symbol.duplicated().any()
 out.to_parquet(P/'cohort.parquet',index=False)
 return out
def fetch(sym):
 url='https://query1.finance.yahoo.com/v8/finance/chart/'+urllib.parse.quote(sym,safe='')+'?period1=1790726400&period2=1798588800&interval=1d&events=div%2Csplits%2CcapitalGains'
 path=C/(sym+'.json')
 assert path.parent==C
 for j in range(3):
  try:
   if path.exists():b=path.read_bytes()
   else:
    time.sleep(.28)
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=22) as r:b=r.read()
   u=json.loads(b)['chart']['result'][0]
   assert u['timestamp'] and u['meta']['symbol'].upper()==sym.upper()
   if not path.exists():path.write_bytes(b)
   return sym,url,len(b),hashlib.sha256(b).hexdigest(),'ok'
  except Exception as e:
   err=str(e)[:120]
   if getattr(e,'code',0)==404:break
   time.sleep(2**j*2 if getattr(e,'code',0)!=429 else 45)
 return sym,url,0,None,err
if __name__=='__main__':
 x=cohort();rows=[]
 with ThreadPoolExecutor(5) as pool:
  for i,r in enumerate(pool.map(fetch,x.symbol.dropna())):
   rows.append(r)
   if i%50==0:print(i,sum(r[-1]=='ok' for r in rows),flush=True)
 pd.DataFrame(rows,columns=['symbol','url','size','sha256','state']).to_csv(P/'bar_manifest.csv',index=False)
 print('done',len(rows),sum(r[-1]=='ok' for r in rows),flush=True)
