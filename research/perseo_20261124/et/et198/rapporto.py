from analisi import *
from html import escape
import sys,re
sys.path.insert(0,'et196')
from stile import style
def num(x,d=2):return f'{x:,.{d}f}'.replace(',',' ').replace('.',',').replace('-','−')
def pct(x):return num(x*100)+'%'
def tab(c,r):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+k+'</th>' for k in c)+'</tr></thead><tbody>'+''.join('<tr class="'+{'L':'good','H':'warn'}.get(str(x[0]),'')+'">'+''.join('<td>'+str(j)+'</td>' for j in x)+'</tr>' for x in r)+'</tbody></table></div>'
def view(n):
 z=np.load(T/(n+'.npz'));return z['nav'][90,:,0][:,z['mesi'][24:]]/1000
lines=[view('L'),view('L199')]
def chart(b):
 top=np.ceil(np.max([x[b] for x in lines])/10)*10
 def y(v):return 230-v*200/top
 a='<div class="chart"><svg viewBox="0 0 760 270" role="img" aria-label="Patrimonio mensile in migliaia di euro">'
 for h in range(0,int(top)+1,10):
  a+=f'<path d="M45 {y(h)}H700" stroke="#dde5e4"/><text x="35" y="{y(h)+4}" text-anchor="end" font-size="12">{h}</text>'
 for i in [0,6,12,18,24,30,34]:
  lab=(pd.Timestamp('2024-01-01')+pd.DateOffset(months=i)).strftime('%m/%y')
  a+=f'<text x="{45+19*i}" y="253" text-anchor="middle" font-size="12">{lab}</text>'
 for data,col,nom,off in [(lines[0][b],'#006554','L',-5),(lines[1][b],'#ab4816','H',5)]:
  pts=' '.join(f'{45+i*19},{y(v):.2f}' for i,v in enumerate(data))
  a+=f'<polyline points="{pts}" stroke="{col}" stroke-width="3" fill="none"/><text x="704" y="{y(data[-1])+4+off}" font-weight="bold" fill="{col}">{nom}</text>'
 return a+'</svg></div>'
def charts():
 p=pd.read_csv(O/'metriche.csv');p=p[p.gruppo=='catalogo']
 rows='<h3>Patrimonio e stress per strategia</h3><p>Apri una strategia per confrontare L, il limite sul singolo ordine, e H, lo stesso limite con filtro adattivo. Patrimonio in migliaia di euro alle aperture mensili.</p>'
 for b in (1,0,2):
  rows+=('<details open>' if b==1 else '<details>')+f'<summary>{mod[b]} · L e H</summary>'+chart(b)
  q=p[p.modello==mod[b]];data=[]
  for key,label in [('A','A'),('L','L'),('Q','Q'),('S','S'),('L199','H')]:
   v=q[q.caso==key];r=v.iloc[0];data.append([label,num(r.finale,0),*[pct(x) for x in v.cagr],int(r.ordini),num(r.costi,0)])
  rows+=tab(['Caso','Finale €','CAGR','Costi alti','Ritardo','Entrambi','Ordini','Costi €'],data)
  rows+='<small>Finale, ordini e costi dello scenario ordinario. Costi in euro per ticket e attrito proporzionale. Slittamento dello stop già nel prezzo. Stress con 30 pb per lato, una seduta di ritardo o entrambi con 20 pb supplementari allo stop.</small></details>'
 return rows
head="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · Liquidità e affidabilità storica</title><style>"""+style+"""summary{padding:10px 0}details{border-top:1px solid #dfe9e8}.chart svg{min-width:520px}td{font-variant-numeric:tabular-nums}h3{margin-top:30px}.cards>div{line-height:1.35}.cards b{margin-bottom:5px}.scroll th{white-space:normal;min-width:97px}@media print{.scroll th{min-width:0}table{white-space:normal}}</style>
<header><div><div class="tag">Perseo ETF · ET198 + ET199 · 22 dicembre 2026</div><h1>Il filtro migliora la graduatoria. Quanto rende il portafoglio?</h1>
<p>Su Trade Republic il punteggio storico aiuta a ordinare gli ETF. Usarlo per escludere famiglie riduce il rendimento di UNICA, UO e X. Conserviamo il catalogo completo.</p>
<div class="cards"><div><b>90 su 90</b>controlli casuali superati per correlazione media su TR</div><div><b>15 su 43</b>piani con una o due famiglie cambiate</div><div><b>−14,92 punti</b>di CAGR su UO con il filtro adattivo</div></div></div></header>
<nav><a href="#intro">Sintesi</a><a href="#liquido">ET198 · Liquidità</a><a href="#storico">ET199 · Prevedibilità</a><a href="#conto">Conti e stress</a></nav><main>
<section id="intro"><div class="tag">Decisione · ricerca su 34 mesi</div><h2>Quale regola tenere?</h2>
<p>UNICA è il riferimento. UO aggiunge gli avvisi settimanali O_7. X combina DIN, O_7 e le due difese di UNICA. I dati dei tre modelli si riferiscono alle stesse date e allo stesso capitale iniziale. I risultati storici non sono previsioni.</p>"""
root='https://github.com/AM1975MA/Test/blob/7ac46ba8135b78aadce1be786085774ded943778/research/perseo_20261124/et/et198/'
def fmt(t):
 t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:'<a href="'+(m[2] if m[2].startswith('https') else root+m[2])+'">'+m[1]+'</a>',escape(t))
 return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
s=head
for part in Path('et198/README.md').read_text().strip().split('\n\n')[1:]:
 if part.startswith('## '):
  ident='liquido' if 'ET198' in part else 'storico'
  s+=f'</section><section id="{ident}"><h2>'+part[3:]+'</h2>'
 elif part.startswith('### '):
  if '### 6.' in part:s+='</section><section id="conto"><div class="tag">ET199 · Conti TR</div>'
  s+='<h3>'+part[4:]+'</h3>'
 elif part.startswith('|'):
  a=[[k.strip() for k in r.strip('|').split('|')] for r in part.splitlines()];s+=tab(a[0],a[2:])
  if 'CAGR L' in part:s+=charts()
 elif part.startswith('22 dicembre'):s+='<p class="foot">'+fmt(part)+'</p>'
 else:s+=('<p class="hint">' if part.startswith('**') else '<p>')+fmt(part)+'</p>'
s+='<p class="foot">Verifica indipendente di 10.920 simulazioni, incluse le ripetizioni, con 2.504.057 movimenti. Scarto massimo di riconciliazione inferiore a un milionesimo di euro. Il campione di mercato resta unico.</p></section></main></html>'
Path('Perseo_ET198_ET199.html').write_text(s)
