"""Recupera anche le linee EUR avviate dal 2025. Solo risposte già scaricate.
Le prime due ricerche hanno privilegiato le sedi con storia più lunga.
Non spostare i simboli già assegnati. Nessun criterio basato sull'esito."""
from pathlib import Path
src=Path('W18/integra.py').read_text()
exec(src[:src.index('partial=')])
base=[json.loads(l) for l in open(P/'linee.jsonl')]
usati={r[4] for r in base}
with open(P/'tutte.jsonl','w') as f:
 for r in base:
  m,i=r[:2]
  if m=='TR' and r[4] is None and i[:2] in ('IE','LU','FR','DE','NL'):
   path=D/(i+'.lookup')
   codes=([y['symbol'] for y in json.loads(path.read_bytes())['quotes'] if y.get('quoteType')=='ETF' and y['symbol'].endswith(('.DE','.MI','.AS','.PA','.BR','.F','.BE','.MC'))] if path.exists() else [])
   codes+=TR[TR['isin']==i].symbol.dropna().tolist()
   if (out/(i+'.html.gz')).exists():codes+=getlist(i)
   found=[]
   for sym in sorted(set(codes)-usati-set(old.symbol)):
    p=D/(sym+'.json')
    if not p.exists():continue
    a=json.loads(p.read_bytes())['chart']['result'][0];mt=a['meta']
    if mt['currency']!='EUR' or mt['instrumentType']!='ETF' or mt['symbol']!=sym or not a.get('timestamp'):continue
    found.append((a['timestamp'][0],sym,mt.get('longName'),len(a['timestamp']),hashlib.sha256(p.read_bytes()).hexdigest()))
   if found:
    t,v,name,n,h=min(found);usati.add(v);r=r[:4]+[v,name,n,h]
    print(i,v,n,pd.Timestamp(t,unit='s').date())
  print(json.dumps(r),file=f)
