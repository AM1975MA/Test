"""Eseguire da radice W16. Dati riservati in W18/privato, nessun rendimento calcolato."""
import re, json,subprocess,hashlib,time,glob,zipfile,concurrent.futures as cf,sys
from pathlib import Path
import pandas as pd
B=Path('W18');P=B/'privato';D=P/'raw';D.mkdir(exist_ok=True)
ua='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36'
old=pd.read_csv('W17/privato/universo.csv')
u=pd.read_csv('D2/inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv')
with zipfile.ZipFile(glob.glob('../inputs/*OLC108*.zip')[0]) as z: x=pd.read_csv(z.open('OLC108/data/UNIVERSE_COVERAGE.csv'))
t=(P/'listino.txt').read_text().split('TRADING UNIVERSE -')[-1]
tr={l[:12]:l[12:].strip() for l in t.splitlines() if re.match(r'^[A-Z]{2}[0-9A-Z]{9}\d\b',l)}
s=set(tr)-set(old['isin'])
ex=r'(?i)\b(ETC|ETN|leveraged|short daily|daily short|inverse|2x|3x|bitcoin|physical gold|physical silver|physical platinum|physical palladium|crypto|ethereum)\b'
TR=u.loc[u['isin'].isin(s)&u.status.eq('AMMISSIBILE')&(u.first_price<'2024')&~u.product_name.str.contains(ex,na=False),['isin','symbol','product_name','family']].copy()
TR=pd.concat([TR,pd.DataFrame([[i,None,tr[i],i] for i in sorted(s-set(u['isin'])) if not re.search(ex,tr[i])],columns=TR.columns)])
EU=x[x.admitted & (x.instrument_type=='ETF')&~x['isin'].isin(set(tr)|set(old['isin'])) & (x.listing_first_date<'2024') & ~x.provider_name.str.contains(ex,na=False)]
us=sorted(set((B/'usa.txt').read_text().split())-set(old.symbol))
def fetch(sym,search=False):
 path=D/(sym+('.lookup' if search else '.json'))
 if path.exists():return json.loads(path.read_bytes())
 for h in (2,1):
  url='https://query%d.finance.yahoo.com/'%h+('v1/finance/search?q='+sym+'&quotesCount=20&newsCount=0' if search else 'v8/finance/chart/'+sym+'?interval=1d&period1=1546300800&period2=1793664000&events=div%2Csplits%2CcapitalGains')
  r=subprocess.run(['curl','-sSL','--max-time','19','-A',ua,url],capture_output=True)
  time.sleep(.32)
  if b'Too Many Requests' in r.stdout:time.sleep(10);return {}
  try:
   o=json.loads(r.stdout)
   if ('quotes' in o if search else o['chart']['result']):path.write_bytes(r.stdout);return o
  except Exception:pass
 return {}
def load(a):
 m,i,sym,desc,fam=a
 if m=='TR':
  syms=[r['symbol'] for r in fetch(i,True).get('quotes',[]) if r.get('quoteType')=='ETF' and r['symbol'].endswith(('.DE','.MI','.AS','.PA','.BR','.F','.BE','.MC'))]
  if pd.notna(sym) and sym.endswith('.DE') and sym not in syms:syms.append(sym)
  syms.sort(key=lambda t: ['DE','MI','AS','PA','BR','MC','F','BE'].index(t.split('.')[-1]))
  syms=[v for v in syms if v not in set(old.symbol)]
 else:syms=[sym]
 for v in syms:
  if not re.fullmatch('[a-zA-Z0-9.-]+',v):continue
  b=fetch(v)
  if not b:continue
  a=b['chart']['result'][0];mt=a['meta']
  if mt['symbol']!=v or mt['currency']!=('USD' if m=='USA' else 'EUR') or mt['instrumentType']!='ETF': continue
  if len(a.get('timestamp',[]))<1 or a['timestamp'][0]>1735689600:continue
  return [m,i,desc,fam,v,mt.get('longName'),len(a['timestamp']),hashlib.sha256((D/(v+'.json')).read_bytes()).hexdigest()]
 return [m,i,desc,fam,None,None,0,None]
groups=[ [('TR',*r) for r in TR.itertuples(index=False,name=None)], [('EU',r['isin'],r.symbol,r.provider_name,r['isin']) for _,r in EU.iterrows()], [('USA',v,v,v,v) for v in us]]
print('candidati',list(map(len,groups)),flush=True)
rows=[g[k] for k in range(max(map(len,groups))) for g in groups if k<len(g)]
with cf.ThreadPoolExecutor(5) as pool, open(P/'schede.jsonl','w') as f:
 for j,r in enumerate(pool.map(load,rows)):
  print(json.dumps(r),file=f,flush=True)
  if j%35==0:print(j,len(list(D.glob('*.json'))),flush=True)
