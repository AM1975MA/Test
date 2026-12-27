"""Raccordo ISIN-sede per le ricerche in euro rimaste senza corrispondenza."""
from pathlib import Path
src=Path('W18/scarica.py').read_text()
exec(src[:src.index('groups=[')])
from html import unescape
import gzip
out=P/'listings';out.mkdir(exist_ok=True)
def getlist(i):
 path=out/(i+'.html.gz')
 if path.exists():s=gzip.decompress(path.read_bytes()).decode('utf-8')
 else:
  link='https://www.justetf.com/en/etf-profile.html?isin='+i
  ans=subprocess.run(['curl','-sSL','--max-time','14','-A',ua,link],capture_output=True)
  time.sleep(.45)
  s=ans.stdout.decode('utf-8',errors='ignore')
  if i not in s or 'etf-trade-data-panel_table-body' not in s:return []
  path.write_bytes(gzip.compress(ans.stdout,mtime=0))
 table=s.split('etf-trade-data-panel_table-body')[1].split('</tbody>')[0]
 options=[]
 for row in table.split('</tr>'):
  tags=re.findall(r'<td [^>]+>(.*?)</td>',row,re.S)
  if len(tags)<3:continue
  name,curr,tick=[unescape(re.sub('<[^>]*>','',v)).strip() for v in tags[:3]]
  code={'Borsa Italiana':'MI','Xetra':'DE','Euronext Amsterdam':'AS','Euronext Paris':'PA','Euronext Brussels':'BR','Bolsa de Madrid':'MC'}.get(name)
  if code and curr=='EUR' and re.fullmatch('[A-Z0-9]{2,9}',tick) and tick+'.'+code not in set(old.symbol):options.append(tick+'.'+code)
 return sorted(options,key=lambda k:['DE','MI','AS','PA','BR','MC'].index(k.split('.')[-1]))
def add(r):
 i=r[1]
 for v in getlist(i):
  b=fetch(v)
  if not b:continue
  d=b['chart']['result'][0];mt=d['meta']
  if mt['symbol']!=v or mt['currency']!='EUR' or mt['instrumentType']!='ETF' or not d.get('timestamp') or d['timestamp'][0]>1735689600:continue
  return r[:4]+[v,mt.get('longName'),len(d['timestamp']),hashlib.sha256((D/(v+'.json')).read_bytes()).hexdigest()]
 return r
partial=P/'extra.jsonl'
done={json.loads(l)[1] for l in open(partial)} if partial.exists() else set()
while True:
 records=[json.loads(l) for l in open(P/'schede.jsonl') if l.endswith('\n')]
 todo=[r for r in records if r[0]=='TR' and r[1][:2] in ('IE','LU','FR','DE','NL') and r[4] is None and r[1] not in done]
 if todo:
  with cf.ThreadPoolExecutor(4) as pool,open(partial,'a') as f:
   for row in pool.map(add,todo):
    done.add(row[1]);print(json.dumps(row),file=f,flush=True)
    if len(done)%25==0:print(len(done),flush=True)
 if len(records)==len(TR)+len(EU)+len(us):break
 time.sleep(6)
additional={json.loads(l)[1]:json.loads(l) for l in open(partial)}
with open(P/'linee.jsonl','w') as f:
 for row in records:print(json.dumps(additional.get(row[1],row)),file=f)
