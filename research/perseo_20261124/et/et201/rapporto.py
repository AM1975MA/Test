from analisi import *
from html import escape
import sys,re
sys.path.insert(0,'et196')
from stile import style
def num(x,d=2):return f'{x:,.{d}f}'.replace(',',' ').replace('.',',').replace('-','−')
def pct(x):return num(x*100)+'%'
def tab(c,r):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+k+'</th>' for k in c)+'</tr></thead><tbody>'+''.join('<tr class="'+{'A · Completa':'good','X':'good'}.get(str(x[0]),'')+'">'+''.join('<td>'+str(j)+'</td>' for j in x)+'</tr>' for x in r)+'</tbody></table></div>'
import json
def graphs():
 ans='<h3>Patrimonio mensile su 10.000 euro</h3><p>Apri un conto per confrontare le curve. Il tratto evidenziato indica febbraio 2026. Valori in migliaia di euro, prima delle imposte.</p>'
 for name,label in [('L','L · Acquisti entro il 5%'),('P','P · Acquisti entro l’1% e maggiorazione sulle uscite grandi')]:
  data=np.load(T/(name+'.npz'));v=data['nav'][90,:,0][:,data['mesi'][24:]]/1000
  ans+=('<details open>' if name=='L' else '<details>')+'<summary>'+label+'</summary>'
  colors=['#325b79','#087b59','#b44316']
  ans+='<div class="leg">'+''.join(f'<b style="color:{c}">{mod[i]}　{num(v[i,-1]*1000,0)} €</b>' for i,c in enumerate(colors))+'</div>'
  ans+='<div class="chart"><svg viewBox="0 0 760 270" role="img" aria-label="Patrimonio mensile"><rect x="542" y="12" width="21" height="218" fill="#ffefdb"/>'
  for h in range(0,51,10):
   y=230-4.2*h;ans+=f'<path d="M42 {y}H732" stroke="#dee6e6"/><text x="34" y="{y+4}" text-anchor="end" font-size="12">{h}</text>'
  for i in [0,6,12,18,24,30,34]:
   lab=(pd.Timestamp('2024-01-01')+pd.DateOffset(months=i)).strftime('%m/%y')
   ans+=f'<text x="{42+20*i}" y="253" text-anchor="middle" font-size="12">{lab}</text>'
  for vec,col in zip(v,colors):
   pts=' '.join(f'{42+20*i},{230-4.2*val:.3f}' for i,val in enumerate(vec))
   ans+=f'<polyline points="{pts}" stroke="{col}" stroke-width="2.6" fill="none"/>'
  ans+='</svg></div>'
  z=pd.read_csv(O/'metriche.csv');z=z[(z.conto==name)&(z.variante=='A')&(z.gruppo=='catalogo')]
  ans+=tab(['Modello','CAGR','Costi alti','Ritardo','Entrambi','Stop','Costi €'],[[b,*[pct(x) for x in r.cagr],int(r.stop.iloc[0]),num(r.costi.iloc[0],0)] for b in mod for r in [z[z.modello==b]]])+'<small>Stop e costi in euro dello scenario ordinario. Costi di transazione e maggiorazioni, con scivolamento dello stop già nel prezzo.</small></details>'
 return ans
def explorer():
 z=np.load(T/'riduzione_TR.npz');tick=np.load('tmp/prices_TR.npz')['tickers'][:-2]
 a=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').loc[tick]
 codes=[[str(i),str(v.symbol),str(v.product_name)] for i,v in a.iterrows()]
 groups=json.loads((T/'gruppi.json').read_text())
 assert len(groups)==34
 raw=json.dumps([codes,groups],ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
 options=''.join(f'<option value="{i}"'+(' selected' if i==33 else '')+'>'+pd.Timestamp(k).strftime('%d/%m/%Y')+'</option>' for i,k in enumerate(z['dates']))
 return """<div class="box"><div class="tag">Strumento locale · Catalogo TR</div><h3>Osserva i gruppi senza eliminare candidati</h3>
<p>Seleziona una data e apri un gruppo. L’ordine è quello disponibile allora. I nomi provengono dal catalogo di ricerca. I gradi di somiglianza sono calcolati a ogni nuova data.</p>
<div class="filters"><label>Prima apertura<select id="period">"""+options+"""</select></label><label>Mostra<select id="kind"><option value="top">Gruppi nei primi dieci</option><option value="many">Gruppi con più codici</option><option value="all">Tutti i gruppi</option></select></label><label>Cerca in tutta la classifica<input id="filter" placeholder="ISIN, nome o simbolo" type="search"></label></div>
<p id="nums" aria-live="polite"></p><div id="list"></div><button id="more" type="button" hidden>Altri 30 gruppi</button>
<small>Il primo numero indica il rango ORIG, contando ogni codice. H conserva il primo membro, M il mediano. La vista conserva tutti i membri classificati. I codici fuori classifica restano nel catalogo originale.</small></div>
<script id="data" type="application/json">"""+raw+"""</script>
<script>
const [codes,groups]=JSON.parse(document.getElementById('data').textContent);
const byId=id=>document.getElementById(id);
let limit=30;
function node(tag,t){const e=document.createElement(tag);e.textContent=t;return e}
function show(){
 const gs=groups[Number(byId('period').value)],kind=byId('kind').value,q=byId('filter').value.trim().toLowerCase();
 const display=gs.filter(([h,v])=>q?v.some(([r,i])=>codes[i].join(' ').toLowerCase().includes(q)):kind==='top'?v[0][0]<=10:kind==='all'||v.length>1);
 const n=gs.reduce((x,g)=>x+g[1].length,0);
 byId('nums').textContent=n+' classificati · '+gs.length+' gruppi · '+(codes.length-n)+' fuori classifica · '+display.length+' gruppi trovati';
 const list=byId('list');list.replaceChildren();
 for(const [h,v] of display.slice(0,limit)){
  const box=document.createElement('details'),count=v.filter(([r,i])=>r<=10).length;
  box.append(node('summary','#'+v[0][0]+' · '+codes[h][1]+' · '+codes[h][2]+' — '+v.length+' nel gruppo, '+count+' nei primi 10'));
  v.forEach(([r,i],j)=>{const a=node('div','#'+r+'   '+codes[i][1]+' · '+codes[i][0]+' · '+codes[i][2]+(j===0?'   [H]':'')+(j===Math.floor((v.length-1)/2)?'   [M]':''));a.className='member';box.append(a)});
  list.append(box)
 }
 if(!display.length)list.append(node('p','Nessun risultato. Cambia mese o ricerca.'));
 byId('more').hidden=display.length<=limit
}
for(const id of ['period','kind','filter'])byId(id).oninput=()=>{limit=30;show()};
byId('more').onclick=()=>{limit+=30;show()};show()
</script>"""
head="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET201 · Validazione TR</title><style>"""+style+"""
summary{padding:10px 0;overflow-wrap:anywhere}details{border-top:1px solid #dfe9e8}.chart svg{min-width:500px}h3{margin-top:24px}.scroll th{white-space:normal;min-width:95px}.leg,.filters{display:flex;flex-wrap:wrap;gap:12px;margin:12px 0}.box{padding:18px;border-radius:10px;background:#f3f8f6;margin:22px 0}.box h3{margin-top:2px}.member{padding:8px 0;font-size:14px;border-top:1px dotted #bdcfce;overflow-wrap:anywhere}input,select,button{display:block;width:100%;margin-top:5px;border-radius:6px;padding:10px;background:white;border:1px solid #aebebe;font:inherit;color:#123445}button{background:#08665d;color:white;cursor:pointer;margin:8px 0}button[hidden]{display:none}label{flex:1 1 200px;min-width:0;font-size:14px}#nums{font-weight:620}.cards b{line-height:1.3}.cards>div{line-height:1.42}.box small{margin-top:16px}@media print{.filters,button{display:none}.chart svg{min-width:0}.scroll th{min-width:0}table{white-space:normal}}</style></head><body>
<header><div><div class="tag">Perseo ETF · ET201 · 22 dicembre 2026</div><h1>Quanto regge il vantaggio di X?</h1>
<p>X supera UNICA nella maggioranza dei panieri. Sul catalogo completo, togliendo febbraio 2026 il vantaggio si inverte. Priorità alla verifica su nuove date.</p>
<div class="cards"><div><b>85 su 90</b>panieri con CAGR più alto di UNICA per X nel conto L</div><div><b>−7,31%</b>patrimonio relativo di X su L senza febbraio 2026</div><div><b>41%</b>righe in meno nella vista per gruppi, con tutti i codici accessibili</div></div></div></header>
<nav><a href="#intro">Sintesi</a><a href="#conti">Conti e stabilità</a><a href="#gruppi">Esplora gli ETF</a><a href="#esito">Decisione</a></nav><main>
<section id="intro"><div class="tag">Verifica storica · Catalogo TR</div><h2>UNICA, UO e X a confronto</h2>
<p>UO aggiunge gli avvisi settimanali O_7 a UNICA. X unisce DIN, O_7 e le due difese di UNICA. Il conto L limita gli acquisti al 5% del volume mediano precedente, P all’1% con una maggiorazione sulle vendite grandi.</p>"""
root='https://github.com/AM1975MA/Test/blob/ed37ffe2a572ef4914c6df7741079199876fdcb0/research/perseo_20261124/et/et201/'
def fmt(t):
 t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:'<a href="'+(m[2] if m[2].startswith('https') else root+m[2])+'">'+m[1]+'</a>',escape(t))
 return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
s=head
for part in Path('et201/README.md').read_text().strip().split('\n\n')[1:]:
 if part.startswith('## '):
  ident='conti' if 'Operatività' in part else 'gruppi' if 'Riduzione' in part else 'esito'
  s+=f'</section><section id="{ident}"><h2>'+part[3:]+'</h2>'
 elif part.startswith('### '):
  if '### 5.' in part:s+=explorer()
  s+='<h3>'+part[4:]+'</h3>'
 elif part.startswith('|'):
  a=[[k.strip() for k in r.strip('|').split('|')] for r in part.splitlines()];s+=tab(a[0],a[2:])
  if 'CAGR L' in part:s+=graphs()
 elif part.startswith('22 dicembre'):s+='<p class="foot">'+fmt(part)+'</p>'
 else:s+=('<p class="hint">' if part.startswith('**') else '<p>')+fmt(part)+'</p>'
s+='<p class="foot">Replica da zero di 21 tabelle. Revisione indipendente di 6.552 percorsi principali e 1.470.672 eseguiti simulati. Risultati di ricerca su dati storici. Nessun ordine reale.</p></section></main></body></html>'
Path('Perseo_ET201.html').write_text(s)
