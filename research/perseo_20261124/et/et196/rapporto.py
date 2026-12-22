from stile import style
from pathlib import Path
import numpy as np,pandas as pd
D=Path(__file__).resolve().parent
def read(n):return pd.read_csv(D/'out'/(n+'.csv'))
def chart():
 z=np.load(D.parent/'tmp196/grezzo.npz');m=z['mesi'][24:];n=z['nav'][90,:3,0][:,m]
 c=['#667d92','#16795f','#b04c23']
 svg='<svg viewBox="0 0 920 320" role="img" aria-label="Valore dei tre conti alle aperture mensili, in euro">'
 for y in range(0,60001,10000):
  h=282-y*.0042
  svg+=f'<path d="M66 {h} H887" stroke="#d7e3e5"/><text x="54" text-anchor="end" y="{h+4}" font-size="13">{y//1000} mila</text>'
 for i,t in [(0,'Gen 24'),(6,'Lug 24'),(12,'Gen 25'),(18,'Lug 25'),(24,'Gen 26'),(30,'Lug 26'),(34,'Nov 26')]:
  svg+=f'<text x="{66+i*24}" y="309" font-size="14" text-anchor="middle">{t}</text>'
 svg+='<rect x="666" width="24" y="23" height="259" fill="#ecddae" opacity=".55"/><text x="678" y="17" text-anchor="middle" font-size="13">Feb 26</text>'
 for k in range(3):
  pts=' '.join(f'{66+24*i},{282-y*.0042:.2f}' for i,y in enumerate(n[k]))
  svg+=f'<polyline points="{pts}" fill="none" stroke="{c[k]}" stroke-width="3.1" stroke-linejoin="round"/>'
 return svg+'</svg>'
def table(cols,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in cols.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def pct(x):return f'{100*x:.2f}%'.replace('.',',')
def num(x):return f'{x:.2f}'.replace('.',',')
def euro(x):return f'{x:,.0f} €'.replace(',','.')
met=read('metriche');a=met.query("caso=='grezzo' and gruppo=='catalogo' and scenario=='base'").iloc[:3]
page='''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo ETF · ET196 | Il confronto su TR</title><style>'''+style+'''svg text{fill:#4a6271} a{font-weight:600}.selector{grid-template-columns:1.75fr 1fr 1fr}@media(max-width:680px){.selector{grid-template-columns:1fr}}.bar{background:#e2eeef;border-radius:4px;overflow:hidden;height:14px;margin:6px 0 12px}.bar div{height:100%;background:#198075}</style>
<header><div><div class="tag">Perseo ETF &nbsp; / &nbsp; ET196 &nbsp; / &nbsp; 22 dicembre 2026</div>
<h1>UO supera i filtri di base. X dipende da febbraio 2026.</h1>
<p>UNICA resta il riferimento. Per la prossima simulazione su Trade Republic darei precedenza a UO, con X in parallelo. Applicando il limite di volume, nessuna delle due supera tutti i criteri sul catalogo.</p><div class="cards"><div><b>+4,04 punti</b>Vantaggio annuo UO su UNICA</div><div><b>+10,55 punti</b>Vantaggio annuo X su UNICA</div><div><b>9 su 90</b>Panieri che superano i filtri per ciascuna variante con il limite di volume</div></div></div></header>
<main><section><div class="tag">01 &nbsp; / &nbsp; Prezzi Xetra in euro</div><h2>Partenza da 10.000 euro liquidi</h2>
<p>Dal 2 gennaio 2024 al 2 novembre 2026. Catalogo di progetto TR. Quote intere a prezzi grezzi, distribuzioni lorde accantonate, costi simulati già sottratti. Mancano quotazioni e conferme di esecuzione del conto TR. Tutti gli importi sono prima delle imposte.</p>'''
page+=table('Strategia|CAGR|Calo max|Sharpe|Sortino|Valore finale|Ordini|Stop|Costi¹',[[r.modello,pct(r.cagr),pct(r.calo),num(r.sharpe),num(r.sortino),euro(r.finale),int(r.ordini),int(r.stop),euro(r.costi)] for r in a.itertuples()])
page+='''<small>¹ Ticket e attrito proporzionale. Lo slittamento addizionale degli stop è incluso nel prezzo. I costi cumulati dipendono anche dalla crescita del capitale. Calo massimo rilevato alle aperture giornaliere.</small>
<div class="legend"><span>● UNICA</span> &nbsp; <b>● UO</b> &nbsp; <b style="color:#b04c23">● X</b> &nbsp; · &nbsp; Valore alle aperture mensili</div><div class="chart">'''+chart()+'''</div>
<p><strong>Il mese decisivo per X.</strong> A febbraio 2026 X guadagna il 23,44% e UNICA perde lo 0,76%. Togliendo solo quel mese, X resta indietro del 3,89% cumulato rispetto a UNICA. Togliendo i tre mesi più favorevoli, X scende a −10,24% e UO mantiene appena +0,12%.</p>
<p><strong>Il lavoro operativo.</strong> UO aggiunge la lettura settimanale O_7 a UNICA. Tre interventi in 34 mesi e 108 giorni con ordini, contro 102 di UNICA. X unisce DIN, O_7 e le protezioni di UNICA. Cinque interventi e 86 giorni con ordini. La lettura non obbliga a negoziare.</p></section>
<section><div class="tag">02 &nbsp; / &nbsp; Robustezza</div><h2>Il risultato cambia con la liquidità</h2>
<p>In 2, 3 e 4 casi rispettivamente per UNICA, UO e X, le quote simulate dello stesso titolo nella giornata superano l’intero volume giornaliero Xetra. Per UO il massimo è 4,66 volte. Altre sedi e fornitori di liquidità potrebbero assorbire parte degli ordini. Le barre giornaliere non consentono di verificarlo.</p>'''
f=read('filtri');pairs=read('confronti')
rows=[]
for nm,label in [('base','D2 rettificato'),('grezzo','Prezzi grezzi'),('capienza','Vincolo di volume')]:
 for b in ['UO','X']:
  sub=f[(f.caso==nm)&(f.modello==b)];s=sub.query("gruppo=='catalogo'").iloc[0];u=sub.query("gruppo=='panieri'").iloc[0]
  win=pairs.query("caso==@nm and gruppo=='panieri' and modello==@b and contro=='UNICA'").iloc[0]
  rows.append([label,b,num(100*s.deltaU),pct(s.residuo),'Sì' if s.passa else 'No',int(win.vince),int(u.passa)])
page+=table('Prova|Modello|Δ CAGR, punti|Senza 3 mesi²|Filtri catalogo|Vince su 90|Passa su 90',rows)
page+='''<small>² Rendimento relativo cumulato dopo aver escluso i tre mesi di maggior vantaggio contro UNICA. Le ultime due colonne riportano le vittorie di CAGR e i passaggi di tutti i filtri sui 90 panieri di verifica, con 30 panieri per ciascuna taglia del 40%, 60% e 80%.</small>
<div class="hint">Il limite simulato taglia gli acquisti al 5% del volume mediano delle 20 sedute precedenti. Vendite e stop restano integrali. La liquidità media di X sale dal 5,96% al 16,53% e il calo massimo del catalogo scende al 19,26%. Sui 90 panieri X riduce il calo rispetto a UNICA in 37 casi contro 63 senza limite. Il dato sul catalogo da solo può essere fuorviante.</div>
<p>Il primario depositato usa le unità della serie rettificata D2. Le verifiche a prezzi grezzi e con il limite di volume sono successive. I costi sono ipotesi comuni, le differenze fra queste tre prove restano esplorative.</p></section>
<section><div class="tag">03 &nbsp; / &nbsp; Esplora la simulazione</div><h2>Costi, ritardi e capitale iniziale</h2><div class="selector">
<label>Prova<select id="caso"><option value="grezzo">Prezzi grezzi · 10.000 €</option><option value="capienza">Grezzi con limite · 10.000 €</option><option value="base">D2 · 10.000 €</option><option value="piccolo">D2 · 2.500 €</option><option value="grande">D2 · 50.000 €</option><option value="lungo">D2 · 58 mesi · 10.000 €</option></select></label>
<label>Universo<select id="gruppo"><option value="catalogo">Catalogo</option><option value="panieri">90 panieri</option><option value="40">Taglia 40%</option><option value="60">Taglia 60%</option><option value="80">Taglia 80%</option></select></label>
<label>Esecuzione<select id="scenario"><option value="base">Base</option><option value="costo">Costi alti</option><option value="ritardo">Ritardo</option><option value="congiunto">Congiunto</option></select></label></div><div id="view"></div>
<small>Mediane separate nei gruppi di panieri. F7 è il controllo sui titoli. C è la versione di X senza O_7. Le differenze possono risentire degli arrotondamenti. 58 mesi dal 3 gennaio 2022, gli altri confronti coprono 34 mesi.</small>
<details open><summary>Ipotesi di esecuzione e filtri</summary><p>Un euro per eseguito. Prima le vendite, poi gli acquisti con disponibilità temporanea aggiuntiva del 5%. Attrito per lato di 15 punti base e ulteriori 10 sugli stop. Stress con 30 punti base, ritardo di una seduta, oppure entrambi con 20 punti base extra sugli stop. Uno stop in apertura usa il minore fra soglia e prezzo di apertura, ridotto dello slittamento. Interessi di cassa e tributi esclusi.</p>
<p>Si richiedono un punto annuo oltre UNICA, almeno il CAGR di F7, perdita aggiuntiva massima di un punto in ciascuno scenario, nessuno svantaggio di rendimento nei tre stress e vantaggio positivo dopo l’esclusione dei tre mesi migliori. Le due strategie devono anche migliorare la base senza O_7.</p></details>
<p>Le bande simultanee al 95% del confronto primario contro UNICA vanno da −7,19 a +15,50 punti annui per UO e da −40,49 a +60,84 per X. I 90 panieri condividono il calendario. Servono osservazioni su date nuove e prezzi effettivamente negoziabili.</p></section>
<section><div class="tag">04 &nbsp; / &nbsp; Prototipo indipendente</div><h2>Un paniere che cambia con i dati disponibili</h2>
<p>Prima di assegnare i punteggi, lo strumento controlla continuità dei dati e liquidità, poi sceglie un rappresentante per famiglia. Il grafico mostra il percorso dell’ultimo aggiornamento simulato, il 1° ottobre 2026.</p>'''
v=read('paniere').iloc[-1]
for k,l in [('catalogo','Anagrafica di riferimento'),('storici','Storico sufficiente'),('liquidi','Liquidità sufficiente'),('famiglie','Un rappresentante per famiglia')]:
 page+=f'<strong>{v[k]}</strong> &nbsp;{l}<div class="bar"><div style="width:{v[k]*100/v.catalogo:.3f}%"></div></div>'
page+='''<p>Su 34 aggiornamenti mensili il paniere comprende da 351 a 598 ETF. Dal secondo mese, mediane di 48 ingressi e 43 uscite. Questi sono cambi nell’elenco dei candidati. Non impongono compravendite.</p>
<p>Nel primo aggiornamento le lacune della fonte avrebbero ridotto la scelta a soli due ETF. Il controllo sulla copertura porta il numero a 366. La verifica con i dati troncati alla vigilia riproduce 34 elenchi su 34, con anagrafica e famiglie storiche ancora da validare.</p>
<div class="hint"><b>Ipotesi per ET197</b><br>Confrontare universo completo, sola qualità e liquidità, sola deduplicazione, filtro combinato e campioni casuali di pari numerosità. Misurare qualità dei segnali, occasioni perse, costo dei cambi e risultati netti. Questa prova di copertura lascia aperta la domanda sul miglioramento del rapporto segnale/rumore.</div></section>
<section><h3>Fonti operative</h3><p><a href="https://support.traderepublic.com/it-it/925">Sedi e modalità</a> · <a href="https://support.traderepublic.com/it-it/784-Are-there-commissions-for-order-execution">Costi</a> · <a href="https://support.traderepublic.com/it-it/3208-Come-faccio-a-negoziare-le-azioni-frazionate">Frazioni</a> · <a href="https://support.traderepublic.com/it-it/765-Why-do-I-get-a-message-that-my-balance-is-insufficient-when-placing-an-order">Margine</a></p><small>Perseo ET196 · Dati D2 e OLC108. Scenari storici simulati. La disponibilità degli ETF su TR nel passato, le condizioni eseguibili alle singole date e la conferma prospettica rimangono da verificare.</small></section></main>
<script>const all='''+met.to_json(orient='records',double_precision=8)+''';
const el=id=>document.getElementById(id),f=x=>x.toLocaleString('it-IT',{maximumFractionDigits:2,minimumFractionDigits:2}),p=x=>f(x*100)+'%';
function show(){
let m=all.filter(a=>['caso','gruppo','scenario'].every(k=>a[k]==el(k).value));
let th='Modello|CAGR|Calo|Sharpe|Sortino|Valore €|Ordini|Stop|Costi €|Giorni con ordini|Cassa'.split('|');
el('view').innerHTML='<div class="scroll"><table><thead><tr>'+th.map(k=>'<th>'+k+'</th>').join('')+'</tr></thead><tbody>'+m.map(x=>'<tr>'+[x.modello,p(x.cagr),p(x.calo),f(x.sharpe),f(x.sortino),f(x.finale),x.ordini,x.stop,f(x.costi),x.giorniOrdini,p(x.cassaMedia)].map(s=>'<td>'+s+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
}
for(let k of ['caso','gruppo','scenario'])el(k).onchange=show;show();
</script></html>'''
(D.parent/'Perseo_ET196.html').write_text(page)
