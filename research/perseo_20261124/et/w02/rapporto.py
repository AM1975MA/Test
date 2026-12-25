from pathlib import Path
import numpy as np,pandas as pd,html,re
R=Path('W02')
def inline(s):
 s=html.escape(s)
 s=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',s)
 return re.sub(r'\[(.*?)\]\((https://[^)]+)\)',r'<a href="\2">\1</a>',s)
def table(rows):
 return '<div class="scroll"><table>'+''.join('<tr>'+''.join('<%s>%s</%s>'%(k,inline(str(x)),k) for x in l)+'</tr>' for i,l in enumerate(rows) for k in ['td' if i else 'th'])+'</table></div>'
def number(x):return ('%+.2f'%x).replace('.',',').replace('-','−')
def plot():
 s=pd.read_csv(R/'ua_mesi.csv')
 a='<figure><b>Valore di 10.000 € su TR</b><p class="meta">Fine di ciascun mese · stessa coppia N per tutte e tre le simulazioni</p><svg viewBox="0 0 760 305" role="img" aria-label="Andamento di N con U-A base, UNICA e U-A con costi maggiorati e ritardo">'
 X=lambda i:76+i*11
 Y=lambda v:260-(v-6000)/14000*230
 for i in [6000,10000,14000,18000]:
  y=Y(i)
  a+=f'<path stroke="#d7e2e8" d="M75 {y}h605"/><text x="66" y="{y+5}" text-anchor="end">{i//1000}.000</text>'
 for i,lab in [(0,'apr 22'),(9,'gen 23'),(21,'gen 24'),(33,'gen 25'),(45,'gen 26'),(55,'nov 26')]:
  a+=f'<text x="{X(i)}" y="286" text-anchor="middle">{lab}</text>'
 leg=''
 for md,sc,c,lab,dy in [('UNICA','base','#5264ad','UNICA',-12),('U-A','insieme','#a34a15','U-A con costi doppi e ritardo',0),('U-A','base','#007260','U-A',12)]:
  l=s[(s.variante=='N')&(s.modello==md)&(s.scenario==sc)].log.values
  v=10000*np.exp(np.r_[0,np.cumsum(l)])
  assert len(v)==56 and v.min()>5000 and v.max()<21500
  pts=' '.join(f'{X(i)},{Y(y):.2f}' for i,y in enumerate(v))
  a+=f'<polyline points="{pts}" stroke="{c}" fill="none" stroke-width="2.8"/><text x="690" y="{Y(v[-1])+dy+5}" fill="{c}">{round(v[-1]):,}</text>'.replace(f'{round(v[-1]):,}',f'{round(v[-1]):,}'.replace(',','.'))
  leg+=f'<span style="color:{c}">● {lab}</span> '
 return a+'</svg><div class="leg">'+leg+'</div></figure>'
result=[];h=0
for s in (R/'README.md').read_text().strip().split('\n\n'):
 if s.startswith('# '):continue
 if s.startswith('## '):
  h+=1
  if h==4:
   r=pd.read_csv(R/'revisioni.csv').query("fase=='post'")
   assert len(r)==23
   lines=[['Data','Effetto marginale (pp)','Da sola (pp)','Differenza finale (€)']]+[[pd.Timestamp(x.data).strftime('%d/%m/%Y'),number(x.effetto_pp),number(x.da_sola_pp),number(x.effetto_euro)] for x in r.itertuples()]
   result.append('<details><summary>Esamina le 23 revisioni TR</summary><p>Effetto marginale = risultato completo meno risultato omettendo solo quella revisione. Da sola = differenza rispetto al calendario mensile aggiungendo soltanto quella revisione. Gli importi confrontano i saldi finali.</p>'+table(lines)+'</details>')
  result.append(f'<h2 id="s{h}">'+inline(s[3:])+'</h2>')
  if h==7:result.append(plot())
 elif s.startswith('|'):result.append(table([[x.strip() for x in row.strip('|').split('|')] for row in s.splitlines() if not row.startswith('|---')]))
 else:result.append('<p>'+inline(s)+'</p>')
assert h==7
a="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · W02 | Origine del 33%</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f6f7;color:#193548;font:17px/1.58 system-ui,sans-serif}main{max-width:1020px;margin:auto;background:white;padding:clamp(16px,5vw,62px)}
header{background:#102e41;color:#fff;padding:clamp(20px,4vw,48px);border-radius:16px}header b{font-size:.8rem;letter-spacing:2px;color:#99e3d4}h1{font-size:clamp(31px,5vw,48px);line-height:1.13;margin:14px 0 28px}.cards{display:flex;flex-wrap:wrap;gap:14px}.cards div{flex:1;min-width:135px;padding-top:10px;border-top:1px solid #8eabb7;font-size:.88rem}.cards strong{display:block;color:#9be9d7;font-size:1.8rem}h2{font-size:1.5rem;line-height:1.24;margin:48px 0 20px;border-top:3px solid #158878;padding-top:16px;break-after:avoid}
a,summary{color:#006c60;font-weight:650}summary{cursor:pointer}nav,.leg{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:.89rem;margin:18px 0}main>p:first-of-type,.meta{color:#547184;font-size:.88rem}
.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-size:.88rem;white-space:nowrap;font-variant-numeric:tabular-nums}th,td{text-align:right;border-bottom:1px solid #dae7e8;padding:11px 9px}th:first-child,td:first-child{text-align:left}th{background:#18455a;color:white}tr:nth-child(even){background:#f1f8f6}figure,details{margin:24px 0;padding:16px;border:1px solid #cee0e0;border-radius:12px}figure{break-inside:avoid}svg{display:block;width:100%;font-size:15px}p:last-child{padding:18px;background:#e6f4f1;border-left:4px solid #007260}p{overflow-wrap:anywhere}
@media print{body{font-size:10pt}main{padding:0}header{color:#153147;background:white}header b,.cards strong{color:#086554}nav{display:none}table{font-size:8pt}td,th{padding:4px}th{color:#102e41}.scroll{overflow:visible}tr,table{break-inside:avoid}h2{margin-top:22px}}
</style><main><header><b>PERSEO ETF　/　W02　·　25 DIC 2026</b><h1>Quanto del 33% dipende dalla scelta degli ETF?</h1><div class="cards"><div><strong>33,00%</strong>U109 storico con U-A<br>82 mesi · TR</div><div><strong>9,70%</strong>Nuovo ranking con U-A<br>55 mesi · TR</div><div><strong>3,44%</strong>Nuovo ranking con U-A<br>55 mesi · costi e ritardo</div></div></header>
<nav><a href="#s7">Conto da 10.000 €</a><a href="#s2">Controlli sui dati</a><a href="#s3">Revisioni</a><a href="#s5">Tre mercati</a><a href="#s6">Significatività</a></nav>"""
Path('/mnt/data').mkdir(exist_ok=True)
Path('/mnt/data/Perseo_W02.html').write_text(a+'\n'.join(result)+'</main></html>')
