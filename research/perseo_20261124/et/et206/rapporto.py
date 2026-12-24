from pathlib import Path
import pandas as pd,numpy as np,json
r=Path('out')
x=pd.read_csv(r/'cataloghi.csv')
y=pd.read_csv(r/'annuali.csv')
z=pd.read_csv(r/'mesi.csv')
d={}
for (a,t,b,s),i in x.groupby(['area','ramo','modello','scenario']):
 key=(a,t,b,s)
 d['|'.join(key)]={v:round(float(i[v].iloc[0]),8) for v in ['cagr','dd','ordini','stop','sharpe','finale','costi']}
for (a,t,b,s),i in y[y.periodo.str.fullmatch(r'\d{4}')].groupby(['area','ramo','modello','scenario']):
 d['|'.join((a,t,b,s))]['years']=i.rendimento.round(8).tolist()
for (a,t,b,s),i in z.groupby(['area','ramo','modello','scenario']):
 d['|'.join((a,t,b,s))]['nav']=[10000]+i.finale.round(2).tolist()
text="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · ET206</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;background:#f4f6f5;color:#142e38;font:16px/1.48 system-ui,sans-serif;max-width:1070px;padding:24px}header{background:#12333c;color:white;border-radius:16px;padding:28px}h1{font-size:clamp(26px,4.2vw,43px);line-height:1.13;letter-spacing:-.04em;margin:12px 0}header p{max-width:820px;margin-bottom:0}small,.note{font-size:14px;color:#516870}header small{color:#92e5cc;font-weight:650;letter-spacing:.1em}section,details{background:#fff;margin-top:16px;padding:21px;border-radius:13px;border:1px solid #dfe6e5}h2{font-size:22px;letter-spacing:-.03em;line-height:1.25;margin:0 0 12px}h3{font-size:17px;margin:18px 0 6px}p{margin:8px 0}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:15px;font-variant-numeric:tabular-nums}td,th{padding:9px 10px;text-align:right;border-bottom:1px solid #e6eced}th{font-size:13px;color:#415c66}td:first-child,th:first-child{text-align:left;position:sticky;left:0;background:white;z-index:1}tr.focus td{background:#e2f5ee;font-weight:680}.neg{color:#a03928}.pos{color:#006951}.form{display:flex;flex-wrap:wrap;gap:14px;margin-bottom:18px}label{font-weight:600;font-size:13px;color:#46636c;flex:1}select{font:15px system-ui;border:1px solid #b6c8c9;padding:9px;border-radius:7px;display:block;margin-top:5px;width:100%;background:#fbfdfc;color:#142e38;min-width:132px}svg{width:100%;display:block}summary{cursor:pointer;font-weight:700}strong{font-weight:680}.bar{padding:12px 15px;border-left:4px solid #d6813a;background:#fff7ed;margin:15px 0}.legend{display:flex;gap:15px;flex-wrap:wrap;font-size:14px}footer{margin:20px 4px;color:#516870;font-size:13px}
@media(max-width:600px){body{padding:9px;font-size:15px}header,section,details{padding:14px}td,th{padding:7px 5px;font-size:12px}h2{font-size:19px}.form{gap:7px}select{font-size:14px}label{min-width:46%}}@media print{body{padding:0;background:white}section,details,table{break-inside:avoid}header{background:white;color:#142e38;padding:0}header small{color:#006951}select{border:0}.scroll{overflow:visible}td,th{font-size:12px}}
</style>
<header><small>PERSEO &nbsp; / &nbsp; ET206 &nbsp; / &nbsp; 24 DIC 2026</small><h1>Quanto vale lo stop adattivo?</h1><p>Sul conto TR prudente, U-A porta il rendimento annuo composto dal 19,69% al 23,65%. Applicando lo stop fisso soltanto a febbraio 2026, il risultato scende al 19,96%. UNICA rimane il riferimento.</p></header>
<section><h2>Rendimenti per anno</h2><p class="note">Dal 2 gennaio 2020 al 2 novembre 2026 · 82 mesi. I primi tre portafogli usano quote frazionarie. TR P misura lo stesso universo con quote intere e vincoli di volume.</p>
<div class="form"><label>Strategia<select id="b"></select></label><label>Selezione<select id="t"><option value="C">Storica C</option><option value="A">Autonoma A</option></select></label><label>Esecuzione<select id="s"><option value="base">Base</option><option value="costo">Costo doppio</option><option value="ritardo">+1 seduta</option><option value="congiunto">Costo e ritardo</option></select></label></div>
<div id="years" class="scroll"></div><p class="note">Ogni anno va dalla prima apertura di gennaio alla prima apertura del gennaio successivo. Il 2026 comprende dieci mesi. Il calo massimo usa tutte le valorizzazioni alle aperture. Il capitale iniziale è 10.000 euro, oppure 10.000 dollari negli USA.</p>
<h3>Capitale a ogni rinnovo mensile</h3><div id="chart"></div><div class="legend" id="legend"></div><p class="note">Scala logaritmica in valuta locale. I saldi includono i costi simulati e precedono le imposte. Nessun cambio valutario.</p>
<h3 id="cap">Confronto con UNICA</h3><div id="diff" class="scroll"></div>
</section>
<section><h2>Quale soluzione scegliere per la verifica?</h2><p>Le tabelle seguenti restano sul conto TR P, selezione storica C. Il rendimento composto è annualizzato. Le 90 varianti del paniere condividono titoli e date.</p>
<div class="scroll"><table><thead><tr><th>Strategia</th><th>CAGR</th><th>Calo max</th><th>Stress</th><th>Mediana 90</th><th>Vittorie</th></tr></thead><tbody>
<tr><td>UNICA</td><td>19,69%</td><td>17,55%</td><td>14,80%</td><td>13,21%</td><td>—</td></tr>
<tr class="focus"><td>U-A</td><td>23,65%</td><td>17,38%</td><td>15,91%</td><td>14,80%</td><td>76/90</td></tr>
<tr><td>X</td><td>22,93%</td><td>17,45%</td><td>16,47%</td><td>15,82%</td><td>81/90</td></tr>
<tr><td>E0013-AO</td><td>24,91%</td><td>25,11%</td><td>15,70%</td><td>16,75%</td><td>79/90</td></tr></tbody></table></div>
<p><strong>U-A</strong> è prima tra le quattro configurazioni che rispettano i limiti iniziali sul rischio e sul rendimento sotto stress. Usa le due posizioni e i pesi di UNICA con lo stop di ET08 aggiornato ogni mese. I segnali settimanali sono disattivati. Sul conto TR P gli stop passano da 58 a 37 e gli ordini da 558 a 484.</p>
<p><strong>X</strong> regge meglio con doppio costo e un giorno di ritardo. Nei sottopanieri batte UNICA rispettando il limite di un punto di calo aggiuntivo in 58 casi su 90, contro i 28 di U-A. Con i nomi F7 storici H trapiantati sulla gestione C, X sale al 25,83% e U-A al 25,26%.</p>
<p><strong>E0013-AO</strong> massimizza il CAGR di TR P su C. Il calo supera quello di UNICA di 7,57 punti. Nella verifica alternativa H rende il 27,21%. La scelta fra H e C cambia due piani sul catalogo TR.</p>
<div class="bar"><strong>Nessuna variante supera tutti i criteri su TR P.</strong> L’intervallo simultaneo al 95% della differenza U-A meno UNICA va da −12,74 a +20,65 punti annui. Eliminando i tre mesi più favorevoli il capitale relativo di U-A scende del 2,66% rispetto a UNICA.</div>
<h3>Il mese decisivo</h3><p>Fino a dicembre 2025 i CAGR su TR P sono 12,75% per U-A e 12,73% per UNICA. Nel febbraio successivo U-A guadagna il 22,40% e UNICA perde lo 0,73%. Il 2 febbraio lo stop fisso fa rivendere subito il fondo sulle miniere aurifere junior, mentre U-A lo tiene fino all’apertura successiva. Il 5 e il 17 febbraio lo stop adattivo evita altre due uscite sui produttori di rame.</p>
<p>Ricalcolando il conto con la soglia fissa il solo 2 febbraio sul primo ETF il CAGR di U-A scende al 22,05%. Ripristinandola il solo 17 febbraio sul secondo scende al 22,43%. Gli effetti interagiscono. Questi controlli sono successivi alla selezione.</p></section>
<section><h2>Quanto dipende dalla selezione storica?</h2>
<p>Il ramo C conserva il calendario e le priorità U109, con sostituzioni F7 ricalcolate in EQ12. Il ramo A ricostruisce anche la selezione iniziale, con 13 mesi di momentum, 66 di U19 e 3 di M5. Riutilizza caratteristiche archiviate. Il divario comprende il calendario e la gestione ricalcolata.</p>
<div class="scroll" id="test"></div><p>Nel controllo progressivo la scelta avviene a gennaio sui dati chiusi entro dicembre. Parte con UNICA, sceglie E0013-A nel 2022, DIN con freno nel 2023 e X dal 2024. Il simulatore mantiene capitale, posizioni, blocchi e costi. Anche questo controllo usa uno storico già studiato.</p></section>
<details open><summary>Componenti e criteri di lettura</summary>
<p>Il confronto copre i quindici livelli documentati, l’indice fino a ET190, i cicli fino a ET205, EQ19D e L04P18 e i riesami delle famiglie precedenti. Per ET01–04 manca il verbale individuale. ET05–09 sono ricostruiti per famiglia. Le prove sono esaminate per decisione. La simulazione riguarda i blocchi di portafoglio compatibili.</p>
<p><b>Selezione.</b> ORIG e U109 a monte, F7 per le coppie, due ETF al massimo e quota liquida. I segnali di ampiezza e direzione, compreso S, restano diagnostici. Le prove su reti temporali, PCA, filtri di prevedibilità e trasferimento USA non giustificano un veto aggiuntivo sul conto. I risultati azionari rimangono separati.</p>
<p><b>Gestione.</b> U usa i pesi di UNICA. D usa DIN, E14 la gestione con revisione delle uscite, E0013 ed E0414 concentrano maggiormente la posizione favorita. F indica stop fisso al 5,5% dalla chiusura precedente. A consente di estenderlo fino al 12% in base a tre volte la volatilità giornaliera stimata su 63 sedute, se il modello lo consente e il mercato non è in allarme. O aggiunge il riesame settimanale O_7. UNICA corrisponde a U-F, UO a U-FO e X a D-AO. F7 è un controllo a tetto comune. PARI usa due metà senza difese.</p>
<p><b>Scelta.</b> Massimo CAGR su TR P con calo massimo entro un punto da UNICA nei tre cataloghi e in P, rendimento composto di P nello stress congiunto almeno pari a UNICA. Il vaglio ulteriore richiede un punto di vantaggio, almeno F7, tenuta nei quattro scenari, maggioranza nei 90 e saldo positivo senza i tre mesi migliori. Le bande usano 5.000 ricampionamenti sincronizzati di blocchi di sei mesi su 304 confronti. Nessuna esclude lo zero.</p>
<p><b>Conti.</b> 76 codici USA, 159 EU e 1.848 TR. Aperture rettificate e frazioni nel confronto comune. P usa prezzi nominali Xetra, dividendi in cassa, quote intere, margine del 5% sugli acquisti, acquisti entro l’1% del volume mediano precedente di 20 sedute, altri 50 punti base sulle uscite oltre il 5%. Base di 15 punti base per lato più un’unità per ordine, altri 10 sugli stop. Stress congiunto con 30 punti base per lato, 20 sugli stop e ritardo di un’apertura. Due ordini U-A e UNICA eccedono il volume Xetra osservato. Disponibilità storica dei titoli, spread e prezzi del broker restano da verificare.</p>
</details><footer>Perseo ETF · Ricerca storica ET206 · 8.904 simulazioni, inclusi i controlli. Le simulazioni non attestano rendimenti futuri o esecuzioni effettive.</footer>
<script>
const data=DATASET, el=id=>document.getElementById(id), areas=['TR','USA','EU','P'],names=['TR','USA','EU','TR P'],colors=['#007966','#204fa3','#b76c05','#95395e'],fmt=(x,n=2)=>x.toLocaleString('it-IT',{minimumFractionDigits:n,maximumFractionDigits:n}),pct=x=>fmt(100*x)+'%',sign=x=>(x>0?'+':'')+fmt(x*100);
const opts=['U-A','UNICA','X','E0013-AO','WF','F7','PARI',...Object.keys(data).filter(x=>x.startsWith('TR|C|')&&x.endsWith('|base')).map(x=>x.split('|')[2])];
[...new Set(opts)].forEach(x=>el('b').add(new Option(x=='WF'?'WF · progressivo':x,x)));
const line=(name,v,focus=false)=>'<tr class="'+(focus?'focus':'')+'"><td>'+name+'</td>'+v.map(x=>'<td class="'+(String(x).startsWith('-')?'neg':'')+'">'+x+'</td>').join('')+'</tr>';
const table=rows=>'<table><thead><tr><th>Misura</th>'+names.map(n=>'<th>'+n+'</th>').join('')+'</tr></thead><tbody>'+rows+'</tbody></table>';
const get=(b,t,s)=>areas.map(a=>data[[a,t,b,s].join('|')]);
function draw(){
let b=el('b').value,t=el('t').value,s=el('s').value;if(b=='WF')t=el('t').value='C';el('t').disabled=b=='WF';
const p=get(b,t,s),ref=get('UNICA',t,s);
el('years').innerHTML=table(Array.from({length:7},(_,i)=>line(i<6?2020+i:'2026 · 10 m',p.map(o=>pct(o.years[i])))).join('')+line('CAGR',p.map(o=>pct(o.cagr)),true)+line('Calo max',p.map(o=>pct(-o.dd)))+line('Capitale',p.map(o=>fmt(o.finale,0)))+line('Sharpe',p.map(o=>fmt(o.sharpe)))+line('Ordini',p.map(o=>o.ordini))+line('Stop',p.map(o=>o.stop)));
el('diff').innerHTML=table(line('CAGR UNICA',ref.map(o=>pct(o.cagr)))+line('Δ punti annui',p.map((o,i)=>sign(o.cagr-ref[i].cagr)),true)+line('Δ calo in punti',p.map((o,i)=>sign(o.dd-ref[i].dd))));
let w=Math.max(330,el('chart').clientWidth),h=245,xx=j=>50+j*(w-65)/82,mx=Math.max(...p.flatMap(o=>o.nav)),mn=Math.min(...p.flatMap(o=>o.nav)),hi=Math.log(mx)+.06,lo=Math.log(mn)-.06,yy=x=>10+(hi-Math.log(x))/(hi-lo)*(h-39);
let svg='<svg role="img" aria-label="Andamento mensile del capitale" viewBox="0 0 '+w+' '+h+'">';
for(let v of [1000,2000,3000,5000,7500,10000,15000,20000,30000,50000,75000,100000,150000,200000,300000])if(yy(v)>=8&&yy(v)<=h-28)svg+='<path d="M47 '+yy(v)+' H'+(w-10)+'" stroke="#dbe4e4"/><text x="43" y="'+(yy(v)+4)+'" text-anchor="end" fill="#46636c" font-size="11">'+v/1000+'k</text>';
for(let j=0;j<=72;j+=12)svg+='<text x="'+xx(j)+'" y="'+(h-5)+'" text-anchor="middle" fill="#46636c" font-size="11">'+(2020+j/12)+'</text>';
p.forEach((v,i)=>svg+='<polyline stroke="'+colors[i]+'" fill="none" stroke-width="2.3" stroke-linejoin="round" points="'+v.nav.map((n,j)=>xx(j)+','+yy(n)).join(' ')+'"/>');el('chart').innerHTML=svg+'</svg>';
el('legend').innerHTML=names.map((n,i)=>'<b style="color:'+colors[i]+'">● '+n+'</b>').join('')}
el('test').innerHTML=table([['U-A storica','U-A','C'],['U-A autonoma','U-A','A'],['Progressivo C','WF','C']].map(([n,b,t])=>line(n,get(b,t,'base').map(o=>pct(o.cagr)))).join(''));
document.querySelectorAll('select').forEach(e=>e.onchange=draw);window.onresize=draw;draw();
</script></html>"""
Path('/mnt/data/Perseo_ET206.html').write_text(text.replace('DATASET',json.dumps(d,separators=(',',':'),allow_nan=False)))
# Mantiene leggibile il confronto principale anche nelle anteprime con JavaScript disattivato.
f=Path('/mnt/data/Perseo_ET206.html')
a=[d[k+'|C|U-A|base'] for k in ('TR','USA','EU','P')]
table='<table><thead><tr><th>Misura</th><th>TR</th><th>USA</th><th>EU</th><th>TR P</th></tr></thead><tbody>'
for k in range(10):
 label=([str(u) for u in range(2020,2026)]+['2026 · 10 m','CAGR','Calo max','Capitale'])[k]
 val=[(x['years'][k] if k<7 else [x['cagr'],-x['dd'],x['finale']][k-7]) for x in a]
 table+='<tr><td>'+label+'</td>'+''.join('<td>'+((f'{v:.2%}' if k!=9 else f'{v:.0f}').replace('.',','))+'</td>' for v in val)+'</tr>'
f.write_text(f.read_text().replace('id="years" class="scroll">','id="years" class="scroll">'+table+'</tbody></table>').replace('<select id="b"></select>','<select id="b"></select><noscript>U-A</noscript>'))
