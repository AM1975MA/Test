from analisi import *
import sys
sys.path.insert(0,'et196')
from stile import style
def num(x,d=2):return f'{x:,.{d}f}'.replace(',',' ').replace('.',',').replace('-','−')
def pct(x):return num(100*x)+'%'
def tab(c,r):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+k+'</th>' for k in c.split('|'))+'</tr></thead><tbody>'+''.join('<tr class="'+{'A':'light','D':'warn','C':'good'}.get(str(x[0]),'')+'">'+''.join('<td>'+str(j)+'</td>' for j in x)+'</tr>' for x in r)+'</tbody></table></div>'
def read(n):return pd.read_csv(O/(n+'.csv'))
def chart(b):
 a=np.load(T/'grezzo.npz');x=a['nav'][:,b,0][:,a['mesi'][24:]]/1000
 a0='<div class="chart"><svg viewBox="0 0 760 285" role="img" aria-label="Patrimonio mensile in migliaia di euro">'
 top=np.ceil(np.max(x[:4])/10)*10
 def y(v):return 247-v*220/top
 for h in range(0,int(top)+1,10):
  a0+=f'<path d="M45 {y(h)}H700" stroke="#dde5e4"/><text x="35" y="{y(h)+4}" text-anchor="end" font-size="12">{h}</text>'
 for i in [0,6,12,18,24,30,34]:
  lab=(pd.Timestamp('2024-01-01')+pd.DateOffset(months=i)).strftime('%m/%y')
  a0+=f'<text x="{45+19*i}" y="270" text-anchor="middle" font-size="12">{lab}</text>'
 for data,col,nom in [(np.median(x[4:],axis=0),'#657492','E'),(x[0],'#007463','A'),(x[3],'#b04b14','D')]:
  pts=' '.join(f'{45+i*19},{y(v):.2f}' for i,v in enumerate(data))
  a0+=f'<polyline points="{pts}" stroke="{col}" stroke-width="3" fill="none"/><text x="704" y="{y(data[-1])+4+{"E":-6,"A":0,"D":6}[nom]}" font-weight="bold" fill="{col}">{nom}</text>'
 return a0+'</svg></div>'
h=f"""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET197 · Paniere dinamico TR</title><style>{style}summary{{padding:10px 0}}details{{border-top:1px solid #dfe9e8}}.chart svg{{min-width:500px}}@media print{{details>summary{{display:block}}}}</style>
<header><div><div class="tag">Perseo ETF · ET197 / TR · 22 dicembre 2026</div><h1>Quanto costa restringere il paniere?</h1>
<p>La soglia di liquidità riduce il peso degli ordini sui volumi osservati. Esclude però opportunità importanti per tutti e tre i modelli. Manteniamo il catalogo completo per la ricerca.</p>
<div class="cards"><div><b>1.848 → 462</b>ETF, mediana arrotondata con D</div><div><b>14 su 34</b>mesi in cui D perde la famiglia migliore</div><div><b>0 su 12</b>confronti sopra tutte le soglie economiche</div></div></div></header>
<nav><a href="#scelte">Filtro</a><a href="#conto">Conto</a><a href="#segnale">Segnale</a><a href="#rischi">Liquidità</a><a href="#verifica">Verifiche</a></nav><main>
<section id="scelte"><div class="tag">01 · Paniere alla prima apertura del mese</div><h2>Il taglio decisivo viene dai volumi</h2>
<p>Delle 86 posizioni previste dai 43 piani originari, tutte superano il controllo di continuità dei dati. La soglia di 150.000 euro ne scarta 24. Solo una di queste ritrova la propria famiglia nel paniere. La sola deduplicazione conserva le famiglie scelte in tutti i piani.</p>"""
u=read('universi')
h+=tab('Filtro|Regola|ETF mediani|Famiglie mediane|Entrate / uscite¹|Piani con stesse famiglie di A',[[x.filtro,k,num(x.mediana,1),num(x.famiglie,1),f'{x.ingressi} / {x.uscite}',str(x.stesseFamiglie)+' / 43'] for x,k in zip(u.itertuples(),['Catalogo','Qualità e liquidità','Un ETF per famiglia','B poi C','90 controlli casuali'])])
h+='<small>¹ Mediane mensili dopo il primo elenco. E abbina il numero di ETF di D per gruppo e mese. La numerosità delle famiglie e il ricambio differiscono. Nessun ordine nasce dal solo cambio di elenco.</small></section><section id="conto"><div class="tag">02 · 2 gennaio 2024 – 2 novembre 2026</div><h2>Il filtro D resta sotto la mediana casuale</h2><p>Da 10.000 euro in contanti. Rendimento composto annuo dopo i costi simulati e prima delle imposte. I cali massimi sono misurati alle aperture. UO aggiunge O_7 a UNICA. X unisce DIN, O_7 e le protezioni di UNICA.</p>'
m=read('metriche');p=m[(m.caso=='grezzo')&(m.scenario=='base')]
h+=tab('Strategia|A|B|C|D|Mediana E|D batte E',[[a,*map(pct,p[p.modello==a].cagr),str(k)+' / 90'] for a,k in zip(names,[34,33,35])])
h+='<p>Apri una strategia per vedere il patrimonio mensile in migliaia di euro e i risultati per filtro. La linea E è la mediana dei 90 patrimoni a ciascuna data.</p>'
for b in (1,0,2):
 a=names[b];q=p[p.modello==a]
 h+=('<details open>' if b==1 else '<details>')+f'<summary>{a} · patrimonio e rischio</summary>'+chart(b)
 h+=tab('Filtro|Finale €|Calo|Sharpe|Sortino|Ordini|Stop|Costi €¹',[[r.filtro,num(r.finale,0),pct(r.calo),num(r.sharpe,3),num(r.sortino,3),num(r.ordini,1),num(r.stop,1),num(r.costi,0)] for r in q.itertuples()])
 h+='<small>¹ Ticket e attrito proporzionale. Ulteriore slittamento incluso nel prezzo di stop. Sharpe e Sortino da rendimenti mensili annualizzati, soglia e rendimento di riferimento nulli. Per E ogni indicatore è la mediana separata.</small></details>'
h+='</section><section id="segnale"><div class="tag">03 · Graduatoria ORIG a 20 sedute</div><h2>Più esiti osservabili, segnale meno stabile</h2>'
q=read('segnali').iloc[[0,1,2,3,5]]
h+=tab('Filtro|Prezzi disponibili|IC medio|Segnale / rumore|Primi 10 − mediana|Decile migliore perso',[[k,pct(r.copertura),num(r.IC,4),num(r.IR_IC,3),pct(r.extra10),pct(r.quota_persa)] for k,r in zip(g,q.itertuples())])
h+='<p>Una sola osservazione per famiglia. IC misura la correlazione per ranghi tra la previsione e il rendimento successivo. Il rapporto segnale/rumore divide la media delle 34 correlazioni per la loro deviazione standard. D supera 28 controlli casuali su 90. A parità di famiglie, la differenza di IC fra D e A è appena +0,00008.</p><div class="hint">I primi dieci di D migliorano di 0,40 punti rispetto ad A nel confronto con le rispettive mediane. L’intervallo al 95% da −0,22 a +0,98 punti comprende zero. I dati mancanti possono alterare il confronto.</div></section>'
h+='<section id="rischi"><div class="tag">04 · Quanto è plausibile la simulazione?</div><h2>Gli ordini più impegnativi diminuiscono</h2><p>La tabella conta le combinazioni di ETF e seduta in cui gli scambi lordi simulati superano il volume di riferimento Xetra. Il volume di una sede non misura la profondità disponibile sul conto.</p>'
y=read('volume');op=read('operazioni')
h+=tab('Filtro|Strategia|Casi|Oltre il 10%|Oltre il 100%|Rotazione annua|Settimane ferme',[[j,b,int(r.slot),int(r.oltre10),int(r.oltre100),num(s.rotazioneAnnua)+'×',str(int(s.settimaneFerme))+' / 148'] for b in names for j in ['A','D'] for r in [y[(y.caso=='grezzo')&(y.gruppo==j)&(y.modello==b)].iloc[0]] for s in [op[(op.filtro==j)&(op.modello==b)].iloc[0]]])
h+='<h3>Scarto di CAGR fra D e A in punti percentuali</h3>'
c=read('confronti')
h+=tab('Scenario nominale|Base|Costi alti|Ritardo|Entrambi',[[r.modello,*[num(100*x) for x in [r.base,r.costo,r.ritardo,r.congiunto]]] for r in c[(c.caso=='grezzo')&(c.confronto=='D-A')].itertuples()])
h+='<p>Con il limite sugli acquisti del 5% del volume mediano precedente, D perde ancora da 21,29 a 28,60 punti annui rispetto ad A. Anche bloccando ogni incremento fuori elenco dalla prima apertura, D resta sotto la mediana casuale.</p></section>'
h+='''<section id="verifica"><div class="tag">05 · Limiti e decisione</div><h2>Mantenere A come riferimento</h2>
<p>Settembre 2024 pesa più di ogni altro mese. Con UO il catalogo guadagna il 17,67% e D perde il 3,60%. Anche togliendo i tre mesi peggiori per D resta uno svantaggio cumulato del 20,59% su UO, del 17,52% su UNICA e dello 0,98% su X.</p>
<p>Le 12 bande simultanee al 95% comprendono zero usando 4.000 calendari a blocchi di sei mesi. I panieri condividono la stessa storia. Il test copre 34 mesi già studiati, con catalogo e famiglie a posteriori. Una verifica indipendente ha riconciliato 7.520 simulazioni inclusi i controlli tecnici.</p>
<details><summary>Regole e assunzioni</summary><p>B richiede 54 sedute attendibili su 60, 18 su 20 e l’ultima, più una mediana a 20 sedute di 150.000 euro. C privilegia il rappresentante più liquido con premio del 20% per chi era già presente. Le misure usano i dati fino alla vigilia.</p><p>Prezzi nominali e distribuzioni lorde separate. Quote intere, margine temporaneo 5%, un euro per eseguito, 15 punti base per lato e 10 aggiuntivi sugli stop. Stress con 30 punti base, ritardo di una seduta o entrambi con 20 punti aggiuntivi sugli stop. Nessun interesse sulla cassa. Mancano spread, negoziabilità storica ed eseguiti reali TR.</p></details>
<div class="hint"><strong>Prossima ipotesi da testare.</strong> Tenere visibili tutte le famiglie, confrontare l’importo effettivo dell’ordine con la liquidità disponibile e misurare il costo di ridurre l’importo o usare un ETF equivalente. Nessuna modifica al conto.</div>
<p class="foot"><a href="https://github.com/AM1975MA/Test/blob/6142b94bd2803e53b6a177f356a49c97d86acf33/research/perseo_20261124/et/et197/PIANO.md">Piano</a> · <a href="https://github.com/AM1975MA/Test/blob/5b8c5a0e6f7a1fa2e1d449e03dff771b01f35d6a/research/perseo_20261124/et/et197/REVISIONE.md">Revisione</a> · Perseo ET197 · 22 dicembre 2026</p></section></main></html>'''
Path('Perseo_ET197.html').write_text(h)
