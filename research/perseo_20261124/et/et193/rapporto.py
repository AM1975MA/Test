from stile import style
from pathlib import Path
import pandas as pd,json
H=Path(__file__).resolve().parent;O=H/'out'
a=pd.read_csv(O/'esiti.csv');t=pd.read_csv(O/'stress.csv');u=pd.read_csv(O/'differenze.csv')
import numpy as np
L={'X':'X · DIN + O_7 + difese','A':'A · DIN','B':'B · DIN + O_7','C':'C · DIN con difese','D':'D · E0013 modulata','E0013':'E0013','UNICA':'UNICA','F7':'F7','E14':'E14','UO':'UNICA + O_7'}
def fmt(x,n=3):return f'{x:.{n}f}'.replace('.',',')
def pc(x):return fmt(100*x,2)+'%'
def tbl(head,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def val(m,gr,label,h=34):
 return a[(a.area==m)&(a.gruppo==gr)&(a.nome==label)&(a.mesi==h)].iloc[0]
def opts(label,obj):
 return '<label>'+label+'<select>'+''.join(f'<option value="{k}">{v}</option>' for k,v in obj)+'</select></label>'
sel=opts('Area',[('TR','Trade Republic'),('USA','USA'),('EU','Europa')])+opts('Universo',[('panieri','90 panieri'),('catalogo','Catalogo')]+[(s,s+'% · 30 panieri') for s in ['40','60','80']])+opts('Periodo',[(34,'34 mesi'),(58,'58 mesi')])+opts('Esecuzione',[('base','Base'),('cost','30 pb per lato'),('lag','Ritardo'),('joint','Combinata')])
data={}
for key,f in t.groupby(['area','gruppo','mesi','scenario']):
 keystr='|'.join(map(str,key));g=f.set_index('nome')
 data[keystr]=[[name,*map(float,g.loc[k,['cagr','DD','Sh','So','deltaG','deltaDD']])] for k,name in L.items()]
assert len(data)==120
h="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET193 | Quale strategia osservare su TR?</title><style>"""+style+"""
.selector{grid-template-columns:repeat(auto-fit,minmax(153px,1fr))}td:first-child,th:first-child{position:sticky;left:0;background:#f1f5f6}td.best{color:#056052;background:#e2f5ef;font-weight:bold}.scroll{max-width:100%}select{max-width:100%}#caption{font-weight:620}.intro{font-size:18px}.row{display:grid;grid-template-columns:155px 1fr 50px;gap:12px;align-items:center;font-size:14px;padding:5px 0}.row b{text-align:right}.bar{height:13px;background:#edf2f2;border-radius:4px;overflow:hidden}.bar i{display:block;height:100%;background:#167665}.bar i.alt{background:#58768a}@media(max-width:580px){.row{grid-template-columns:110px 1fr 40px;gap:5px;font-size:13px}td,th{padding:9px 7px}}@media print{#inter{display:none}.scroll{overflow:visible}}</style>
<header><div><div class="tag">Perseo ETF &nbsp; / &nbsp; ET193 &nbsp; / &nbsp; 21 dicembre 2026</div>
<h1>DIN con O_7 e difese migliora su TR. Quanto conta un solo mese?</h1>
<p>La combinazione X guida i dieci modelli per CAGR, Sharpe e Sortino mediani sui panieri TR. Sul catalogo, togliendo il solo febbraio 2026, perde il vantaggio su UNICA.</p>
<div class="cards"><div><b>55,78%</b>CAGR mediano · 90 TR</div><div><b>21 su 90</b>Superano tutti i criteri</div><div><b>5 su 143</b>Interventi O_7 · catalogo TR</div></div></div></header>
<nav><a href="#scelta">Priorità TR</a><a href="#aree">Tre mercati</a><a href="#episodi">Singoli episodi</a><a href="#inter">Confronto interattivo</a><a href="#metodo">Metodo</a></nav>
<main><section id="scelta"><div class="tag">01 · Decisione per Trade Republic</div><h2>UNICA + O_7 ha la precedenza nella prossima verifica</h2>
<p>Il piano dà priorità a chi passa sul catalogo TR e poi su più panieri. UNICA + O_7 passa sul catalogo e in 32 casi su 90. Il suo margine residuo sul catalogo è appena +0,13% cumulato rispetto a UNICA, una volta tolti i tre mesi più favorevoli. Anche questa scelta è fragile.</p>
<p><strong>X resta la sfidante.</strong> Supera tutti i requisiti tranne quello sulla concentrazione sul catalogo. E0013 e la versione modulata superano i tre cataloghi, ma solo 7 panieri TR e 2 terne complete. Come confronto ad alto rendimento terrei E0013 originale per semplicità. UNICA rimane il riferimento. Nessuna promozione operativa.</p>"""
for group,title in [('panieri','Mediane su 90 panieri TR'),('catalogo','Catalogo TR completo')]:
 rows=[]
 for k in L:
  r=val('TR',group,k)
  rows.append([L[k],pc(r.cagr),pc(r.DD),fmt(r.Sh),fmt(r.So),pc(r.joint),fmt(r.ordini,1).replace(',0',''),str(r.passa) if group=='panieri' else ('Base' if k=='UNICA' else 'Sì' if r.passa else 'No')])
 h+='<h3>'+title+'</h3>'+tbl('Modello|CAGR|Calo max|Sharpe|Sortino|CAGR stress¹|Ordini|Passa',rows)
h+="""<small>2 gennaio 2024 – 2 novembre 2026. Netto dei costi simulati, prima delle imposte. Il calo massimo è espresso come perdita positiva, misurata alle aperture. ¹ Costi maggiorati, ritardo e aggravio sugli stop insieme. I conteggi dei superamenti usano tutti gli scenari. UNICA è la base del filtro.</small>
<div class="hint"><strong>Il costo della scelta.</strong> X guadagna 6,59 punti di CAGR rispetto a UNICA + O_7 sul catalogo TR e riduce il calo di 1,09 punti. Con un’apertura di ritardo ottiene il 57,83% contro il 57,86%. Con lo stress combinato il rendimento torna superiore, ma il calo sale al 28,87% contro il 28,14%.</div></section>
<section id="aree"><div class="tag">02 · Trasferibilità</div><h2>Il miglioramento rispetto a DIN si concentra su TR</h2>
<p>A indica DIN, B aggiunge O_7, C aggiunge le sole difese. Il motore mantiene le scelte e lo stop adattivo di DIN. Applica prima il tetto di crisi e il blocco da shock di UNICA. Gli avvisi O_7 possono spostare temporaneamente i pesi tra i due ETF attivi. Sulle tre aree, X non supera tutti i criteri in nessuna terna di panieri.</p>"""
rows=[]
for m in ['TR','USA','EU']:
 for group in ['panieri','catalogo']:
  r=val(m,group,'X');d=val(m,group,'A')
  rows.append([m+(' · 90' if group=='panieri' else ' · catalogo'),pc(r.cagr),fmt(100*(r.cagr-d.cagr),2),pc(r.DD),fmt(r.Sh),fmt(r.So),pc(r.joint),str(r.passa)+'/'+str(r.n)])
h+=tbl('Universo|CAGR X|Δ vs DIN (pp)|Calo max|Sharpe|Sortino|CAGR stress|Passa',rows)
h+="""<h3>Quanto aggiunge ogni componente sui 90 TR?</h3>"""
rows=[]
for k in ['A','B','C','UNICA','UO','D','E0013']:
 r=u.query("nome=='X' and riferimento==@k and gruppo=='panieri' and area=='TR' and mesi==34").iloc[0]
 rows.append([L[k],fmt(100*r.deltaG,2),fmt(100*r.appG,2),r.vinceG,r.vinceTre,r.stressTutti,r.restaSenzaTre])
h+=tbl('X rispetto a|Δ mediane¹|Δ appaiato¹|CAGR ↑|Tutti e tre ↑|Stress²|Senza 3 mesi³',rows)
h+="""<small>¹ Punti di CAGR. Differenza delle due mediane e mediana degli scarti conto per conto. I conteggi indicano quanti panieri su 90 migliorano nel CAGR, nei tre indicatori insieme (CAGR, Sharpe, Sortino), ² almeno pareggiano in ciascuno stress e ³ conservano un vantaggio cumulato tolti i tre contributi più favorevoli contro il confronto indicato.</small>
<h3>Gli effetti si sommano quasi esattamente</h3><p>O_7 aggiunge 1,62 punti di CAGR mediano a DIN protetta. Le difese aggiungono 1,71 punti a DIN con O_7. Gli avvisi attuati sono identici con e senza protezioni. L’interazione X − C − B + A sul logaritmo del capitale è positiva in 79 panieri TR, ma la mediana equivale ad appena 0,069 punti base cumulati. La differenza fra i quattro CAGR mediani è −0,16 punti, perché il conto mediano può cambiare.</p></section>
<section id="episodi"><div class="tag">03 · Prove di esclusione</div><h2>Le difese sul catalogo TR dipendono da aprile 2025</h2><p>Ogni riga riparte dall’inizio e disabilita un solo evento. Gli interventi successivi possono cambiare. Il contributo è il CAGR originale meno il CAGR ricalcolato, in punti percentuali.</p>"""
rows=[]
for r in pd.read_csv(O/'omissioni_cataloghi.csv').query("area=='TR'").sort_values('inizio').itertuples():
 date=lambda v:pd.Timestamp(v).strftime('%d/%m/%Y')
 rows.append([r.tipo,date(r.inizio)+(' – '+date(r.fine) if r.inizio!=r.fine else ''),r.giorni,pc(r.cagr),pc(r.DD),fmt(100*r.effetto,3),fmt(100*r.controC,3)])
h+=tbl('Evento tolto|Date|Sedute attive|CAGR senza|Calo senza|Contributo|Δ vs C',rows)
h+="""<p>Eliminando l’unica crisi si torna esattamente a DIN + O_7. Togliendo il migliore degli avvisi, il 15 giugno 2026, restano 1,36 punti di CAGR su DIN protetta. L’avviso del 10 agosto ha invece ridotto il CAGR di 0,08 punti.</p>
<p>Sui 90 TR i 388 interventi O_7 si concentrano in 21 date, le 167 difese in 10 intervalli con 9 inizi distinti. Togliendo a turno qualsiasi avviso, X batte ancora C in 67 panieri. Togliendo a turno qualsiasi episodio difensivo, batte B in 33 e lo pareggia in altri 30. Dopo qualsiasi singola omissione, batte DIN in 75.</p>
<h3>Un mese rimosso dal rendimento è una prova diversa</h3><p>Sul catalogo TR il vantaggio cumulato relativo di X su UNICA scende a −4,40% senza febbraio 2026 e a −10,48% senza febbraio 2026, giugno 2024 e aprile 2025. Questo calcolo lascia invariati i piani successivi. La dipendenza da febbraio riguarda il confronto con UNICA. Contro DIN il residuo dopo i tre mesi migliori resta positivo (+1,50%).</p>
<p>Nei 90 TR il filtro dei tre mesi contro UNICA passa in 32 casi. Con tutti i cinque filtri comuni ne restano 26. Chiedendo anche di migliorare C, ne rimangono 21 (6, 9 e 6 nelle tre taglie). Sul periodo sovrapposto di 58 mesi X passa in 30/90 e fallisce ancora sul catalogo.</p></section>
<section id="inter"><div class="tag">04 · Verifica interattiva</div><h2>Confronta le 120 configurazioni</h2><div class="selector">"""+sel+"""</div><p id="caption" aria-live="polite"></p><div id="target" class="scroll"></div>
<p class="small">In verde il miglior valore di ciascuna colonna tra i dieci modelli, prima dell’arrotondamento. Scarti in punti percentuali rispetto a UNICA nello stesso scenario. I risultati sui panieri sono mediane separate.</p></section>
<section id="metodo"><div class="tag">05 · Metodo e limiti</div><h2>Lo storico non dimostra superiorità statistica</h2>
<p>Per X contro DIN protetta sui 90 TR la banda simultanea al 95% della differenza dei CAGR mediani va da −4,95 a +8,20 punti. Tutti i 162 confronti includono zero con blocchi di 6 mesi, anche ripetendo a 3 e 12 mesi. Su 4.000 calendari comuni ne restano rispettivamente 3.994, 3.990 e 3.991 con rapporti definiti. I panieri sovrapposti condividono le date. Le frequenze di successo non sono probabilità future.</p>
<details open><summary>Campione, costi e filtri</summary><p>USA 76 ETF in USD, EU 159 e TR 1.848 in EUR. Un catalogo e 30 panieri per ciascuna taglia del 40%, 60%, 80% in ogni area. Capitale iniziale 10.000 unità, stato ereditato. Controllo dal 3 gennaio 2022, O_7 e difese su DIN dal 2 gennaio 2024. Costo per lato 15 punti base più un’unità per ordine. Stress a 30 punti base, un’apertura di ritardo e combinazione con altri 10 punti base sugli stop.</p><p>CAGR su giorni effettivi. Sharpe e Sortino su rendimenti mensili, tasso e soglia zero, annualizzazione con radice di 12. Deviazione campionaria per Sharpe e radice della media dei quadrati della parte negativa su tutti i mesi per Sortino.</p>
<p>Per passare occorrono almeno un punto di CAGR su UNICA, almeno il CAGR di F7, al massimo un punto di calo aggiuntivo in ogni scenario, CAGR almeno pari a UNICA in ogni stress e residuo positivo dopo i tre mesi migliori contro UNICA. O_7 deve inoltre migliorare la base corrispondente. Una terna richiede tre superamenti allo stesso indice nelle tre aree.</p></details>
<p class="hint">Il controllo indipendente riproduce i 1.092 percorsi e le 1.756 omissioni con gli stessi dati e motore. Restano da verificare disponibilità storica su TR, strumenti cessati, rendimenti totali, valuta, spread e orari. Prima di un test su dati nuovi occorre fissare potenza, durata, riesame e arresto.</p>
<p class="foot"><a href="https://github.com/AM1975MA/Test/blob/197ac7826073c25eca98338bedef32abbbbe9494/research/perseo_20261124/et/et193/PIANO.md">Piano prima del calcolo</a> · <a href="https://github.com/AM1975MA/Test/blob/f65e35539525236e9630c80d636484125846e260/research/perseo_20261124/et/et193/out/principale.csv">Dati aggregati</a> · Perseo ET193 · Simulazione storica</p></section></main>
<script>const data="""+json.dumps(data,allow_nan=False,separators=(',',':'))+""";
const inputs=Array.from(document.querySelectorAll('select')),fmt=(x,n=3)=>x.toFixed(n).replace('.',','),pc=x=>fmt(100*x,2)+'%';
function render(){
 const a=data[inputs.map(s=>s.value).join('|')],m=[1,2,3,4].map(j=>(j===2?Math.min:Math.max)(...a.map(v=>v[j])));
 document.getElementById('caption').textContent=inputs.map(s=>s.selectedOptions[0].textContent).join(' · ');
 let h='<table><thead><tr>'+['Strategia','CAGR','Calo','Sharpe','Sortino','Δ CAGR','Δ calo'].map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>';
 a.forEach((v,i)=>{h+='<tr><td>'+v[0]+'</td>'+[1,2,3,4].map(j=>'<td class="'+(v[j]===m[j-1]?'best':'')+'">'+(j<=2?pc(v[j]):fmt(v[j]))+'</td>').join('')+v.slice(5,7).map(x=>'<td>'+fmt(100*x,2)+'</td>').join('')+'</tr>'});
 document.getElementById('target').innerHTML=h+'</tbody></table>'
}inputs.forEach(s=>s.onchange=render);render();</script></html>"""
(H.parent/'Perseo_ET193.html').write_text(h)
