from pathlib import Path
import numpy as np,pandas as pd,html,re
R=Path('W03')
def inline(s):
 s=html.escape(s)
 s=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',s)
 return re.sub(r'\[(.*?)\]\((https://[^)]+)\)',r'<a href="\2">\1</a>',s)
def table(rows):
 return '<div class="scroll"><table>'+''.join('<tr>'+''.join('<%s>%s</%s>'%(k,inline(str(x)),k) for x in l)+'</tr>' for i,l in enumerate(rows) for k in ['td' if i else 'th'])+'</table></div>'
def number(x):return ('%+.2f'%x).replace('.',',').replace('-','−')
def plot():
 nav=pd.read_csv(R/'nav_TR.csv',parse_dates=['data']).set_index('data')
 q=nav.groupby(nav.index.to_period('M')).first()
 assert len(q)==56
 a='<figure><b>Valore dei due conti TR in euro</b><div class="leg"><span style="color:#5361a1">● Ridge fisso</span><span style="color:#007968">● Selezione economica</span></div><svg viewBox="0 0 760 315" role="img" aria-label="Conti TR da aprile 2022 a novembre 2026 con evidenza della decisione di settembre 2025">'
 X=lambda i:76+i*11
 Y=lambda v:260-(v-5000)/35000*225
 for i in [5000,10000,15000,20000,25000,30000,35000,40000]:
  y=Y(i)
  a+=f'<path stroke="#d7e2e8" d="M75 {y}h605"/><text x="66" y="{y+5}" text-anchor="end">{i//1000}.000</text>'
 for i,lab in [(0,'apr 22'),(9,'gen 23'),(21,'gen 24'),(33,'gen 25'),(45,'gen 26'),(55,'nov 26')]:
  a+=f'<text x="{X(i)}" y="286" text-anchor="middle">{lab}</text>'
 i=q.index.get_loc('2025-09')
 a+=f'<rect x="{X(i)}" y="32" width="11" height="228" fill="#efd5a2" opacity=".7"/><text x="{X(i)+6}" y="20" text-anchor="middle" fill="#86511a">settembre 2025</text>'
 for k,c in [('E','#007968'),('R','#5361a1')]:
  v=q[k].values
  assert v.min()>=5000 and v.max()<=40000
  pts=' '.join(f'{X(j)},{Y(y):.2f}' for j,y in enumerate(v))
  s=f'{round(v[-1]):,}'.replace(',','.')
  a+=f'<polyline points="{pts}" stroke="{c}" fill="none" stroke-width="2.8"/><text x="688" y="{Y(v[-1])+5}" fill="{c}">{s}</text>'
 return a+'</svg><div class="meta">Prima apertura di ogni mese. Il calo massimo riportato nelle tabelle usa tutte le sedute.</div></figure>'
result=[];h=0
for s in (R/'README.md').read_text().strip().split('\n\n'):
 if s.startswith('# '):continue
 if s.startswith('## '):
  h+=1
  if h==4:
   r=pd.read_csv(R/'rimozioni.csv');assert len(r)==18
   lines=[['Data','Correlazione R','Correlazione E','Contributo al CAGR (pp)','Differenza finale (€)']]+[[pd.Timestamp(x.data).strftime('%d/%m/%Y'),f'{x.rho_r:.3f}'.replace('.',','),f'{x.rho_e:.3f}'.replace('.',','),number(x.contributo_pp),number(x.euro)] for x in r.itertuples()]
   result.append('<details><summary>Esamina le 18 sostituzioni su TR</summary><p>Ogni riga confronta il conto completo con il conto in cui il secondo ETF torna quello del riferimento soltanto in quella data. I contributi non sono additivi.</p>'+table(lines)+'</details>')
  if h==5:
   t=pd.read_csv(R/'anni.csv').query('area=="TR" and metodo=="E"')
   lines=[['Anno','Mesi','Rendimento R','Rendimento E']]+[[v.anno,v.mesi,number(v.riferimento)+'%',number(v.rendimento)+'%'] for v in t.itertuples()]
   result.append('<details><summary>Confronta i rendimenti per anno su TR</summary>'+table(lines)+'</details>')
  result.append(f'<h2 id="s{h}">'+inline(s[3:])+'</h2>')
  if h==3:result.append(plot())
 elif s.startswith('|'):result.append(table([[x.strip() for x in row.strip('|').split('|')] for row in s.splitlines() if not row.startswith('|---')]))
 else:result.append('<p>'+inline(s)+'</p>')
assert h==7
a="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · W03 | Scelta del secondo ETF</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f6f7;color:#193548;font:17px/1.58 system-ui,sans-serif}main{max-width:1020px;margin:auto;background:white;padding:clamp(16px,5vw,62px)}
header{background:#102e41;color:#fff;padding:clamp(20px,4vw,48px);border-radius:16px}header b{font-size:.8rem;letter-spacing:2px;color:#99e3d4}h1{font-size:clamp(31px,5vw,48px);line-height:1.13;margin:14px 0 28px}.cards{display:flex;flex-wrap:wrap;gap:14px}.cards div{flex:1;min-width:135px;padding-top:10px;border-top:1px solid #8eabb7;font-size:.88rem}.cards strong{display:block;color:#9be9d7;font-size:1.8rem}h2{font-size:1.5rem;line-height:1.24;margin:48px 0 20px;border-top:3px solid #158878;padding-top:16px;break-after:avoid}
a,summary{color:#006c60;font-weight:650}summary{cursor:pointer}nav,.leg{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:.89rem;margin:18px 0}main>p:first-of-type,.meta{color:#547184;font-size:.88rem}
.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-size:.88rem;white-space:nowrap;font-variant-numeric:tabular-nums}th,td{text-align:right;border-bottom:1px solid #dae7e8;padding:11px 9px}th:first-child,td:first-child{text-align:left}th{background:#18455a;color:white}tr:nth-child(even){background:#f1f8f6}figure,details{margin:24px 0;padding:16px;border:1px solid #cee0e0;border-radius:12px}figure{break-inside:avoid}svg{display:block;width:100%;font-size:15px}p:last-child{padding:18px;background:#e6f4f1;border-left:4px solid #007260}p{overflow-wrap:anywhere}
@media print{body{font-size:10pt}main{padding:0}header{color:#153147;background:white}header b,.cards strong{color:#086554}nav{display:none}table{font-size:8pt}td,th{padding:4px}th{color:#102e41}.scroll{overflow:visible}tr,table{break-inside:avoid}h2{margin-top:22px}}
td:first-child,th:first-child{white-space:normal;min-width:126px}td{max-width:510px}tr td:last-child:nth-child(2){white-space:normal}svg{min-width:450px}figure{overflow:auto}details+details{margin-top:8px}
</style><main><header><b>PERSEO ETF　/　W03　·　25 DIC 2026</b><h1>Come scegliere il secondo ETF</h1><div class="cards"><div><strong>18,51%</strong>Ridge fisso su TR</div><div><strong>25,00%</strong>Selezione economica su TR</div><div><strong>18,49%</strong>Stessa selezione, ripristinando la coppia di riferimento solo il 2 settembre 2025</div></div></header>
<nav><a href="#s1">Tre mercati</a><a href="#s2">Precisione</a><a href="#s3">18 sostituzioni</a><a href="#s4">Conto TR</a><a href="#s5">Significatività</a><a href="#s6">Cronologia</a><a href="#s7">Filtro fisso</a></nav>"""
Path('/mnt/data').mkdir(exist_ok=True)
Path('/mnt/data/Perseo_W03.html').write_text(a+'\n'.join(result)+'</main></html>')
