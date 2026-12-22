from base195 import *
from stile import style
import json
from html import escape
def data(n):
 return pd.read_csv(O/(n+'.csv'))
def js(n):return data(n).to_json(orient='records',double_precision=8)
labels=['Nessuna esclusione','Miniere di oro e argento','Materiali','Tecnologia','Finanza','Energia','Industria','Salute','Comunicazioni','Consumi discrezionali','Beni essenziali','Servizi di pubblica utilità','Immobiliare','Semiconduttori','Banche']
def select(s,l,a):
 return '<label>'+l+'<select id="'+s+'">'+''.join('<option value="'+k+'"'+(' selected' if k=='oro_argento' else '')+'>'+v+'</option>' for k,v in a)+'</select></label>'
def table(cols,body):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in cols.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in body)+'</tbody></table></div>'
def pct(x):return ('%.2f'%(100*x)).replace('.',',')+'%'
a=data('esiti');t=a.query('area=="TR" and mesi==34');b=t.query('gruppo=="catalogo" and esclusione=="integro"')
c=t.query('gruppo=="catalogo" and esclusione=="oro_argento"')
u=t.query('gruppo=="panieri" and esclusione=="oro_argento"')
html='''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · ET195 | Dipendenza dai settori</title><style>'''+style+''' .bar{background:#d7e9ef;border-radius:4px;display:inline-block;height:10px;width:62%;margin-left:10px;text-align:left}.bar i{display:block;background:#0b7b70;height:100%;border-radius:4px}.selector{grid-template-columns:1fr 2fr 1fr}.small{max-width:980px}@media(max-width:680px){.selector{grid-template-columns:1fr}} </style>
<header><div><div class="tag">Perseo ETF &nbsp; / &nbsp; ET195 &nbsp; / &nbsp; 22 dicembre 2026</div>
<h1>Come cambia TR senza gli ETF sulle miniere d’oro e d’argento</h1>
<p>Il modello trova alternative in tutti i piani. Il rendimento scende per tutte e quattro le strategie e cambia la prima in classifica. Nessuna finalista supera tutti i filtri sul catalogo ridotto.</p>
<div class="cards"><div><b>39,03%</b>CAGR di X su TR senza minerari</div><div><b>75 su 90</b>Panieri in cui X batte UNICA</div><div><b>21 su 90</b>Panieri in cui X supera tutti i filtri</div></div></div></header>
<main><section><div class="tag">01 &nbsp; / &nbsp; La prova principale</div><h2>Da 1.848 a 1.840 ETF prima di scegliere</h2>
<p>Storico D2 dal 2 gennaio 2024 al 2 novembre 2026. CAGR annuo composto al netto degli attriti simulati, calo massimo alle aperture espresso come perdita positiva. Le ultime due colonne riguardano i 90 panieri TR.</p>'''
html+=table('Modello|CAGR integro|CAGR ridotto|Calo ridotto|Sharpe|Sortino|Mediana ridotta|Filtri su 90',[[p.modello,pct(o.cagr),pct(p.cagr),pct(p.dd),f'{p.sharpe:.2f}'.replace('.',','),f'{p.sortino:.2f}'.replace('.',','),pct(q.cagr),q.passa if p.modello!='UNICA' else '—'] for o,p,q in zip(b.itertuples(),c.itertuples(),u.itertuples())])
html+='''<p><b>X</b> combina DIN, la lettura settimanale O_7 e le due difese di UNICA. Ottiene 6,45 punti annui più di UNICA sul catalogo ridotto. Il calo massimo si riduce di 2,76 punti. Rispetto alla propria versione senza O_7 guadagna 1,48 punti, con cinque interventi e 18 ordini aggiuntivi.</p>
<p><b>UO</b> aggiunge O_7 a UNICA. Sul catalogo ridotto i tre interventi portano 0,92 punti di CAGR, sotto la soglia di un punto. Nello stress congiunto il margine scende a −0,25 punti. <b>E0013</b> perde 53,31 punti di CAGR rispetto al proprio catalogo integro e il calo sale dal 27,15% al 33,20%.</p>
<div class="hint"><b>Decisione di ricerca</b><br>UNICA resta il riferimento. Per una verifica in simulazione su TR terrei UO per la continuità sul catalogo e X per la tenuta nei panieri ridotti. E0013 resta un confronto di rendimento. Nessun avvio o cambio operativo.</div></section>
<section><div class="tag">02 &nbsp; / &nbsp; Sostituzioni</div><h2>12 piani modificati su 43</h2>
<p>Dieci piani contenevano direttamente ETF esclusi. Il 3 gennaio 2025 e il 2 luglio 2026 cambia invece la proposta F7 a monte. Tutti i 43 piani conservano due titoli. Per X, in ciascuno dei 13 ingressi alternativi si osserva almeno un acquisto simulato prima del piano successivo.</p>'''
v=pd.read_csv(T/'TR_metalli.csv').query('gruppo=="catalogo" and modello=="X"')
html+=table('Piano TR di X|Motivo|Nuovo ingresso rispetto al piano originale|Acquisto',[[pd.Timestamp(x.giorno).strftime('%d/%m/%Y'),'Diretto' if x.diretto else 'Indiretto',escape(x.nome),'Sì' if x.acquisto else 'No'] for x in v.itertuples()])
html+='''<p>Nei 90 panieri X cambia 967 piani su 3.870. Dei 1.166 ingressi, 1.017 comportano un acquisto. L’energia è la destinazione più frequente con 347 ingressi e 297 acquisti associati. Si conta la presenza nuova rispetto al piano originale della stessa data, anche se il titolo era già in portafoglio.</p>
<p class="small">ET194 azzerava a pesi osservati il contributo di tre codici. X ed E0013 ottenevano rispettivamente 40,81% e 43,82%. Qui vengono tolti otto codici prima delle scelte. La differenza fra i due test combina ampiezza dell’esclusione e nuova gestione del portafoglio.</p></section>
<section><div class="tag">03 &nbsp; / &nbsp; Concentrazione temporale</div><h2>Il vantaggio di X dipende da pochi mesi</h2>
<p>Nel catalogo TR ridotto, febbraio 2026, settembre 2026 e giugno 2024 sono i tre mesi più favorevoli a X rispetto a UNICA. Escludendo solo il primo, resta un vantaggio cumulato del 5,62%. Escludendoli tutti e tre il saldo relativo diventa −2,38%. La stessa prova su 58 mesi sovrapposti dà esito positivo per X, con CAGR del 30,33% contro 23,95%.</p>
<p>Il margine di 6,45 punti ha una banda simultanea al 95% da −20,74 a +33,64 punti. Sulla differenza delle mediane dei 90 panieri il margine di 4,65 punti ha banda da −22,84 a +32,14. Entrambe includono zero. I panieri condividono calendario e titoli.</p></section>
<section><div class="tag">04 &nbsp; / &nbsp; Tutti i confronti</div><h2>Esplora una sola esclusione alla volta</h2>
<p>Su TR, X ha il CAGR mediano più alto in tutte le 14 esclusioni. Sul catalogo supera ogni filtro solo togliendo tecnologia o energia. UO supera i filtri in 10 casi ed E0013 in 5. Nei cataloghi USA ed EU E0013 supera i filtri rispettivamente in 10 e 8 delle 12 esclusioni attive. I gruppi si sovrappongono.</p><div class="selector">'''
html+=select('area','Area',[(m,m) for m in ['TR','USA','EU']])+select('sec','Esclusione',zip(sectors,labels))+select('mesi','Orizzonte',[('34','34 mesi'),('58','58 mesi')])
html+='''</div><div id="view"></div><noscript>Apri il rapporto in un browser con JavaScript per esplorare le altre combinazioni. I dati sono anche nei CSV.</noscript>
<p class="small">Il margine tra mediane sottrae i due CAGR mediani. Il margine appaiato è la mediana delle 90 differenze. La colonna “Senza 3” indica il rendimento relativo cumulato dopo aver tolto fino a tre mesi di maggiore vantaggio in log, senza cambiare la gestione. Gli ordini includono gli stop. I costi sono in USD per USA, in EUR per EU e TR.</p></section>
<section><div class="tag">05 &nbsp; / &nbsp; Limiti e verifica</div><h2>Cosa misura la simulazione</h2>
<p>Classificazione per mandato dedicato. Metalli fisici ed esposizioni indirette nei fondi diversificati restano ammessi. USA ed EU non hanno ETF dedicati alle miniere d’oro e d’argento nei cataloghi di progetto. Per questa prova fungono solo da controlli invariati.</p>
<p>Previsioni storiche e modelli di sviluppo fissi. Dal 2020 si ricalcolano graduatorie ammissibili, proposte e veti F7, diversificazione, pesi, avvisi, stop e rientri. 90 panieri per area, 30 per ciascuna taglia del 40%, 60% e 80%, più il catalogo. Non si reintegrano i codici eliminati.</p>
<details open><summary>Filtri ET193 e ipotesi contabili</summary><p>Almeno un punto annuo oltre UNICA e almeno quanto F7. Calo aggiuntivo massimo di un punto in tutti gli scenari, vantaggio non negativo nei tre stress e positivo senza i tre mesi migliori. UO e X devono anche migliorare la base senza O_7. 10.000 unità iniziali, quote frazionarie, 15 punti base per lato più una unità per ordine. Stress con 30 punti base, ritardo di un’apertura, entrambi con altri 10 punti base sugli stop. Sharpe e Sortino da rendimenti mensili, soglia zero, annualizzazione √12.</p></details>
<details><summary>Incertezza, revisione e dati</summary><p>4.000 calendari comuni a blocchi circolari di 6 mesi, sensibilità 3 e 12. Massimo scarto standardizzato di 508 confronti su 532, con 24 degeneri. Verifica indipendente delle 1.080 righe di risultati e controlli e di 34.295.940 eseguiti simulati prima dei riusi. Dati storici D2 fino al 2 novembre 2026. Restano da validare la disponibilità degli strumenti alle date storiche, gli strumenti cessati, i rendimenti totali, i cambi e le reali condizioni di esecuzione. Nessuna evidenza prospettica.</p></details></section></main>
<script>const rows='''+js('esiti')+',cov='+js('copertura')+',labels='+json.dumps(dict(zip(sectors,labels)))+''';
const el=id=>document.getElementById(id), f=x=>x.toFixed(2).replace('.',','), pct=x=>f(100*x)+'%', pp=x=>(x>0?'+':'')+f(x*100);
const tbl=(heads,body)=>'<div class="scroll"><table><thead><tr>'+heads.split('|').map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+body.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
function display(){
 const m=el('area').value,h=el('sec').value,n=+el('mesi').value,c=cov.find(x=>x.area==m&&x.esclusione==h);
 const a=rows.filter(x=>x.area==m&&x.esclusione==h&&x.mesi==n),cat=a.filter(x=>x.gruppo=='catalogo'),pan=a.filter(x=>x.gruppo=='panieri');
 let t='<div class="hint"><b>'+m+' · '+labels[h]+' · '+n+' mesi</b><br>'+c.rimossi+' ETF rimossi su '+c.universo+'. '+c.panieriToccati+' panieri con almeno un codice rimosso.'+(!c.rimossi&&h!='integro'?' Controllo invariato, settore assente.':'')+'</div>';
 t+='<h3>Catalogo · differenze in punti annui</h3>'+tbl('Modello|CAGR|Δ integro|Δ UNICA|Calo|Sharpe|Sortino|Filtri',cat.map((x,i)=>[x.modello,pct(x.cagr),pp(x.diffIntegro),i?pp(x.diffU):'—',pct(x.dd),f(x.sharpe),f(x.sortino),i?(x.passa?'Sì':'No'):'Rif.']));
 t+=tbl('Modello|Ordini|Costi|Stop|Δ costi alti|Δ ritardo|Δ congiunto|Senza 3',cat.map((x,i)=>[x.modello,x.ordini,f(x.costi),x.stop,...(i?[pp(x.cost),pp(x.lag),pp(x.joint),pct(x.senza3)]:['—','—','—','—'])]));
 t+='<h3>90 panieri · mediane e frequenze</h3>'+tbl('Modello|CAGR|Calo|Sharpe|Sortino|Δ mediane|Δ appaiato|Batte UNICA|Filtri',pan.map((x,i)=>[x.modello,pct(x.cagr),pct(x.dd),f(x.sharpe),f(x.sortino),...(i?[pp(x.diffU),pp(x.deltaU),x.batteU,x.passa]:['—','—','—','—'])]));
 el('view').innerHTML=t;
}
for(const k of ['area','sec','mesi'])el(k).onchange=display;display();
</script></html>'''
(R/'Perseo_ET195.html').write_text(html)
