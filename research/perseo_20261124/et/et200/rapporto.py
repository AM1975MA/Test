from analisi import *
from html import escape
import sys,re
sys.path.insert(0,'et196')
from stile import style
def num(x,d=2):return f'{x:,.{d}f}'.replace(',',' ').replace('.',',').replace('-','−')
def pct(x):return num(x*100)+'%'
def tab(c,r):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+k+'</th>' for k in c)+'</tr></thead><tbody>'+''.join('<tr class="'+{'A':'good','E':'warn'}.get(str(x[0]),'')+'">'+''.join('<td>'+str(j)+'</td>' for j in x)+'</tr>' for x in r)+'</tbody></table></div>'
z=np.load(T/'L.npz')
lines=z['nav'][90::91,:,0][:,:,z['mesi'][24:]]/1000
assert lines.shape==(5,3,35)
np.testing.assert_array_equal(lines[0],lines[1])
np.testing.assert_array_equal(lines[0],lines[2])
def chart(b):
 top=np.ceil(np.max([x[b] for x in lines])/10)*10
 def y(v):return 230-v*200/top
 a='<div class="chart"><svg viewBox="0 0 760 270" role="img" aria-label="Patrimonio mensile in migliaia di euro">'
 for h in range(0,int(top)+1,10):
  a+=f'<path d="M45 {y(h)}H700" stroke="#dde5e4"/><text x="35" y="{y(h)+4}" text-anchor="end" font-size="12">{h}</text>'
 for i in [0,6,12,18,24,30,34]:
  lab=(pd.Timestamp('2024-01-01')+pd.DateOffset(months=i)).strftime('%m/%y')
  a+=f'<text x="{45+19*i}" y="253" text-anchor="middle" font-size="12">{lab}</text>'
 for h,col,dash in [(0,'#006554','none'),(3,'#57409b','6 4'),(4,'#ab4816','none')]:
  data=lines[h,b]
  pts=' '.join(f'{45+i*19},{y(v):.2f}' for i,v in enumerate(data))
  a+=f'<polyline points="{pts}" stroke="{col}" stroke-dasharray="{dash}" stroke-width="2.7" fill="none"/>'
 return a+'</svg></div>'
def charts():
 p=pd.read_csv(O/'metriche.csv');p=p[(p.gruppo=='catalogo')&(p.conto=='L')]
 rows='<h3>Patrimonio e stress per strategia</h3><p>Apri una strategia per vedere il patrimonio alle aperture mensili, in migliaia di euro. Le linee di A, B e C coincidono.</p>'
 for b in (1,0,2):
  rows+=('<details open>' if b==1 else '<details>')+f'<summary>{mod[b]} · 10.000 euro iniziali</summary><b style="color:#006554">A · Monitoraggio</b>　<b style="color:#57409b">D · Peso (tratteggio)</b>　<b style="color:#ab4816">E · Conferma</b>'+chart(b)
  q=p[p.modello==mod[b]];data=[]
  for h,k in enumerate(variants):
   v=q[q.variante==k].set_index('scenario').loc[sc];r=v.iloc[0];data.append([k,num(lines[h,b,-1]*1000,0),*[pct(x) for x in v.cagr],int(r.ordini),int(r.stop),num(r.costi,0)])
  rows+=tab(['Regola','Finale €','CAGR','Costi alti','Ritardo','Entrambi','Ordini','Stop','Costi €'],data)
  rows+='<small>Finale, ordini, stop e costi dello scenario ordinario. Costi in euro per ticket e attrito proporzionale. Slittamento dello stop già nel prezzo. Le tre colonne di stress riportano il CAGR.</small></details>'
 return rows
head="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET200 · Quanto costa attendere?</title><style>"""+style+"""summary{padding:10px 0}details{border-top:1px solid #dfe9e8}.chart svg{min-width:520px}td{font-variant-numeric:tabular-nums}h3{margin-top:30px}.cards>div{line-height:1.35}.cards b{margin-bottom:5px}.scroll th{white-space:normal;min-width:97px}@media print{.scroll th{min-width:0}table{white-space:normal}}</style></head><body>
<header><div><div class="tag">Perseo ETF · ET200 · 22 dicembre 2026</div><h1>Quanto costa aspettare una conferma?</h1>
<p>Su UO, la conferma aggiuntiva riduce gli ordini da 243 a 227. Il portafoglio simulato finisce con 7.886 euro in meno. Il calo massimo rimane vicino al 20%.</p>
<div class="cards"><div><b>0 su 43</b>coppie cambiate nel catalogo TR con spareggio o penalità</div><div><b>10 su 14</b>nuovi obiettivi rinviati fra gli ETF meno prevedibili</div><div><b>4 su 90</b>panieri in cui la conferma migliora il CAGR, per ciascun modello</div></div></div></header>
<nav><a href="#intro">Catalogo TR</a><a href="#grafici">Conti e stress</a><a href="#decisioni">Cinque regole</a><a href="#robustezza">90 panieri</a></nav><main>
<section id="intro"><div class="tag">Simulazione storica · 34 mesi</div><h2>Quale regola tenere?</h2>
<p>UNICA è il riferimento. UO aggiunge gli avvisi settimanali O_7. X combina DIN, O_7 e le due difese di UNICA.</p>"""
root='https://github.com/AM1975MA/Test/blob/1bb9ac4efcbf87c8e9f546f40e780c6ebba8060b/research/perseo_20261124/et/et200/'
def fmt(t):
 t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:'<a href="'+(m[2] if m[2].startswith('https') else root+m[2])+'">'+m[1]+'</a>',escape(t))
 return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
s=head
for part in Path('et200/README.md').read_text().strip().split('\n\n')[1:]:
 if part.startswith('## '):
  ident='decisioni' if 'graduatoria' in part else 'robustezza'
  s+=f'</section><section id="{ident}"><h2>'+part[3:]+'</h2>'
 elif part.startswith('### '):
  s+='<h3>'+part[4:]+'</h3>'
 elif part.startswith('|'):
  a=[[k.strip() for k in r.strip('|').split('|')] for r in part.splitlines()];s+=tab(a[0],a[2:])
  if 'CAGR A' in part:s+='</section><section id="grafici">'+charts()
 elif part.startswith('22 dicembre'):s+='<p class="foot">'+fmt(part)+'</p>'
 else:s+=('<p class="hint">' if part.startswith('**') else '<p>')+fmt(part)+'</p>'
s+='<p class="foot">La revisione indipendente ha riconciliato 10.920 percorsi TR con 2.480.045 eseguiti simulati. Lo scarto massimo è inferiore a un milionesimo di euro. La replica da zero ha riprodotto tutte le 18 tabelle.</p></section></main></body></html>'
Path('Perseo_ET200.html').write_text(s)
