"""Rapporto interattivo di EQ02. Tutte le tabelle sono prodotte dagli esiti depositati."""
from pathlib import Path
import pandas as pd,numpy as np,json
D=Path(__file__).parent
def read(n):return pd.read_csv(D/'out'/(n+'.csv'))
def num(v):return f'{float(v):.2f}'.replace('.',',')
def pct(v):return num(100*v)+'%'
def grid(headers,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in headers.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'
res=read('sintesi');c=read('curve');h=read('fattoriale');scs=['base','cost','lag','joint']
data={}
for r in res.itertuples():
    k=r.strategia
    v=c[(c.config==r.config)&(c.scenario==r.scenario)&(c.strategia==k)].nav
    assert len(v)==35 and abs(v.iloc[-1]-r.finale)<.01
    data[r.config+k+r.scenario]=[pct(r.cagr),pct(r.drawdown),num(r.sharpe),num(r.sortino),pct(r.mediana),pct(r.r2026),int(r.ordini),round(r.costi),v.round().astype(int).tolist()]
base=grid('Strategia|CAGR|Calo max|Sharpe|Sortino|2026¹|CAGR stress',[[t+' · '+k,*data[t+k+'base'][:4],data[t+k+'base'][5],data[t+k+'joint'][0]] for t in 'ABC' for k in ['UNICA','UO','X','E0414']])
factor=grid('Versione di X|CAGR|Calo max|2026¹|Mediana²|CAGR stress',[[name,*map(pct,[a.cagr,a.drawdown,a.r2026,a.mediana,h.query('codice==@j and scenario=="joint"').cagr.iloc[0]])] for j,name in [(0,'A originaria'),(1,'Solo DIN'),(2,'Solo O_7'),(3,'DIN + O_7'),(4,'Solo Freno'),(8,'Solo mercato'),(15,'B completa')] for a in h.query('codice==@j and scenario=="base"').itertuples()])
html="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · EQ02 · Strategie azionarie</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f0f3f2;color:#123445;font:16px/1.53 system-ui,sans-serif}
main{width:min(1040px,96%);margin:16px auto}section,header{padding:clamp(16px,3vw,32px);border:1px solid #d6e0df;background:#fff;margin:14px 0;border-radius:15px}
header{background:#102e41;color:white}header p{max-width:790px;color:#dfebec}small{color:#486373;display:block;font-size:.86em;margin-top:8px}header small{color:#a7ead1;letter-spacing:.11em;font-weight:650;margin-top:0}
h1{font-size:clamp(28px,4vw,41px);line-height:1.13;margin:12px 0;letter-spacing:-.03em}h2{font-size:1.45em;margin:0 0 .45em;line-height:1.2}
p{margin:.5em 0 1em}p:last-child{margin-bottom:0}table{width:100%;font-size:.91em;font-variant-numeric:tabular-nums;white-space:nowrap;border-collapse:collapse}
th,td{text-align:right;border-bottom:1px solid #dee5e5;padding:8px}th:first-child,td:first-child{text-align:left;font-weight:660}th{color:#526a76;font-size:.88em}
tr:last-child td{border-bottom:0}.scroll{overflow:auto}select{font:inherit;margin:5px 12px 5px 0;background:#e8f4f1;color:#075b54;border-radius:6px;border:1px solid #a7c7c1;padding:7px;max-width:100%}svg{display:block;width:100%;min-width:540px}
.compare tbody tr:nth-child(4n+1){border-top:2px solid #a8bbbf}.compare tbody tr:nth-child(4n+3){background:#ecf6f5}
.warn{background:#fffaf0;border-color:#e4d7b9}a{color:#036456}
@media print{body{background:white}section,header{break-inside:avoid}table{font-size:11px}}
</style><main><header><small>PERSEO &nbsp; / &nbsp; EQ02 &nbsp; / &nbsp; 22 DIC 2026</small><h1>Il riaddestramento di X aiuta soprattutto sotto stress</h1>
<p>Con le stesse coppie, il CAGR di X passa dal 28,28% al 29,30% nella simulazione base e dal −4,18% all’11,81% con esecuzione ritardata e costi più alti. UNICA mantiene il rendimento più elevato nel caso base.</p></header>
<section><h2>Confronta gli addestramenti</h2>
<p><b>A</b> replica EQ01 con selezione azionaria e calibrazioni ETF. <b>B</b> ricalibra anche i moduli di gestione sulle azioni. <b>C</b> combina i dati di azioni ed ETF USA anche nella selezione. Tutte le versioni possono acquistare solo azioni.</p>
<label>Strategia <select id="str"><option>X</option><option>UNICA</option><option>UO</option><option>E0414</option></select></label>
<label>Esecuzione <select id="sc"><option value="base">Base</option><option value="cost">Costi maggiori</option><option value="lag">Una seduta di ritardo</option><option value="joint">Stress combinato</option></select></label>
<div class="scroll"><svg id="chart" viewBox="0 0 900 288" role="img" aria-label="Valore dei tre conti in dollari alle prime aperture mensili"></svg></div>
<div class="scroll"><table><thead><tr><th>Versione</th><th>CAGR</th><th>Calo max</th><th>Sharpe</th><th>Sortino</th><th>Mediana²</th><th>2026¹</th><th>Ordini</th><th>Costi USD</th></tr></thead><tbody id="results"></tbody></table></div>
<small>10.000 USD dal 2 gennaio 2024 al 2 novembre 2026. Grafico alle prime aperture mensili. I cali massimi sono calcolati alle aperture giornaliere. ¹ Dal 2 gennaio 2026 al 2 novembre 2026, rendimento cumulato. ² CAGR mediano sui 20 sottocampioni da 800 azioni nello scenario scelto.</small>
</section>
<section class="compare"><h2>Le dodici combinazioni sulle 1.000 azioni</h2>"""+base+"""
<small>Le prime cinque misure usano i costi base. Il riferimento passivo SPY ottiene un CAGR lordo del 19,61% e un calo massimo del 19,77%. Stesse date e stessa valuta.</small>
<p>In modalità B, X riduce gli ordini da 407 a 271 e gli stop da 73 a 39. La versione C cambia 25 coppie su 34. Nel 2026 X con addestramento misto perde il 9,02%, contro il 42,67% di B. Sul periodo intero rende meno di B.</p></section>
<section><h2>Quale parte di X merita un altro test?</h2>
<p>Confronto esplorativo delle 16 combinazioni possibili. Ogni riga indica quali moduli della versione A sono sostituiti con quelli di B. DIN assegna i pesi, O_7 rivaluta la coppia durante il mese, Freno modifica gli stop e il modulo di mercato regola l’esposizione e il rientro.</p>"""+factor+"""
<p>Riaddestrare solo DIN e O_7 ha migliorato il rendimento di X rispetto ad A in 17 sottocampioni su 20 nella base. La mediana sotto stress resta negativa, −2,69%. La combinazione è stata individuata dopo il confronto principale.</p></section>
<section class="warn"><h2>Quanto è solido il risultato?</h2>
<p>Con costi maggiori e ritardo, X nella versione B precede X nella versione A in 18 sottocampioni su 20, che condividono molte azioni e le stesse date. Ricampionando i 34 mesi in blocchi di sei, il 95% centrale delle differenze di CAGR va da −21,18 a +49,79 punti. Il segno resta incerto.</p>
<p>Calendario comune, capitale frazionabile e 1 USD per ordine più 15 punti base per lato, elevati a 30 nello scenario più costoso. Lo stress combinato aggiunge una seduta di ritardo e 10 punti base sulle uscite per stop. Sharpe e Sortino annualizzati su rendimenti mensili, riferimento zero. Nessuna imposta o conversione EUR.</p>
<p>Il campione USA deriva dalla composizione di dicembre 2026 e può omettere società uscite in precedenza. Le simulazioni non verificano gli eseguiti di Trade Republic. Nessuna promozione operativa. <a href="PROVA">Piano e fonti</a>.</p></section></main>
<script>const D="""+json.dumps(data,ensure_ascii=False,separators=(',',':'))+""";
const el=id=>document.getElementById(id);
function draw(){
 const colors=['#4b50b5','#00765e','#af5316'],labels=['A · Ibrida','B · Azioni','C · Mista'],q=['A','B','C'].map(t=>D[t+el('str').value+el('sc').value]);
 const top=Math.ceil(Math.max(...q.flatMap(row=>row[8]))/10000)*10000;
 const x=i=>65+i*23.8,y=v=>250-224*v/top;let out='';
 for(let v=0;v<=top;v+=top>50000?20000:top<=20000?5000:10000){out+='<path d="M65 '+y(v)+'H876" stroke="#dce6e6"/><text x="58" y="'+(y(v)+4)+'" text-anchor="end" fill="#466171" font-size="14">'+v.toLocaleString('it-IT')+'</text>'}
 for(let i of [0,6,12,18,24,30,34])out+='<text x="'+x(i)+'" y="276" text-anchor="middle" fill="#466171" font-size="14">'+String(i%12+1).padStart(2,'0')+'/'+(24+Math.floor(i/12))+'</text>';
 q.forEach((r,j)=>{out+='<polyline points="'+r[8].map((v,i)=>x(i)+','+y(v)).join(' ')+'" fill="none" stroke="'+colors[j]+'" stroke-width="'+(j===0?3.5:2.5)+'" stroke-dasharray="'+(j===1?'7 3':'none')+'"><title>'+labels[j]+'</title></polyline>'});
 el('chart').innerHTML=out;el('results').innerHTML=q.map((r,j)=>'<tr><td style="color:'+colors[j]+'">● '+labels[j]+'</td>'+r.slice(0,8).map(v=>'<td>'+v.toLocaleString('it-IT')+'</td>').join('')+'</tr>').join('');
}el('str').onchange=el('sc').onchange=draw;draw()</script></html>"""
(D/'Perseo_EQ02.html').write_text(html.replace('PROVA','https://github.com/AM1975MA/Test/blob/f89ef5da8f5effb5124b3591969d00b19fd91830/research/perseo_20261124/equity/eq02/PIANO.md'))
