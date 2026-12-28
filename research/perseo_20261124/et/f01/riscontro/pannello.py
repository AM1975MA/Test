"""Vista locale autocontenuta per il confronto dei layer."""
from comune import *
import json
from html import escape
R=P/'riferimento'
a=pd.read_csv(R/'confronti.csv')
b=pd.read_csv(R/'periodi.csv')
s=pd.read_csv(R/'stress.csv');s=s[s.scenario!='cap_rit'].rename(columns={'scenario':'periodo'})
data=pd.concat([a,b,s],ignore_index=True);data.periodo=data.periodo.astype(str)
base=pd.read_csv(Q/'conti.csv');base=base[base.gruppo=='FULL']
t=base.query('scenario==3 and metodo in ["BP","COPPIA_R","P1_R","P2_R","PARI_R","SOLO1_R","SOLO2_R","RELATIVA","SOLO_E","QUALITA"]')
labels={'BP':'Riferimento BP','COPPIA_R':'Coppia ritarata','P1_R':'Concentrazione sul primo','P2_R':'Concentrazione sul secondo','PARI_R':'Pesi uguali','SOLO1_R':'Primo e cassa','SOLO2_R':'Secondo e cassa','RELATIVA':'RELATIVA','SOLO_E':'SOLO_E','QUALITA':'QUALITA'}
titoli=dict(PARI='Dividere il capitale a metà?',TUTTO1='Trasferire il peso al primo ETF?',TUTTO2='Trasferire il peso al secondo ETF?',SOLO1='Togliere il secondo e tenere cassa?',SOLO2='Togliere il primo e tenere cassa?',attiva='Attivare il filtro W40?',calibra='Correggere la stima grezza?',soglia20='Alzare la soglia da 5 a 20 pb?',errore='Usare l’errore stimato anziché 5 pb?',errore20='Usare l’errore stimato anziché 20 pb?',attesa='Consentire l’attesa in cassa?',prudenza='Ampliare i casi di attesa?',ingresso='Aggiungere un ingresso alla sola attesa?',rango='Cambiare graduatoria per l’alternativa?',esposizione='Usare l’esposizione RELATIVA?',stop='Stringere lo stop?',rientro='Aggiungere una seduta prima del rientro?',soloE='Consentire soltanto la sostituzione?',soloL='Consentire soltanto la liquidità?',giorno='Ritardare il rientro su RELATIVA?')
assert set(titoli)==set(data.domanda)-{'BP','incremento'}
scopes={'82':'Intero periodo · 82 mesi','57':'Dopo l’avvio · 57 mesi','2020-23':'2020–2023','2024-26':'2024–ottobre 2026','positivo':'Volume positivo · senza ritardo','ritardo':'Volume positivo · ritardo 1','vol10':'Limite 10% · senza ritardo','vol1':'Stress 1% · attriti elevati'}
def options(items):return ''.join(f'<option value="{k}">{escape(v)}</option>' for k,v in items.items())
ht="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · F01 · Confronto dei layer</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f4ef;color:#162e38;font:16px/1.5 system-ui,sans-serif;font-variant-numeric:tabular-nums}main{max-width:1060px;margin:auto;padding:30px 24px}header{background:#123343;color:#fcfdfc;border-radius:14px;padding:24px 30px 25px}small,.top{font-size:12px;letter-spacing:1.6px;font-weight:650;text-transform:uppercase}header small{color:#92decb}h1{font-size:clamp(25px,4vw,36px);line-height:1.15;letter-spacing:-.7px;margin:12px 0}h2{font-size:22px;letter-spacing:-.5px;line-height:1.25;margin:6px 0 12px}p{margin:8px 0 14px}header p{margin:0;max-width:77ch;color:#e3eef0}section{padding:21px 24px;background:white;border-radius:14px;border:1px solid #dce1dc;margin-top:16px}.top{color:#117065}.note,footer{font-size:14px;color:#425b67}.ctrl{display:flex;flex-wrap:wrap;gap:14px;align-items:end;margin:15px 0 18px}.ctrl label{font-size:13px;font-weight:650;flex:1;min-width:200px}select{font:500 15px system-ui;display:block;width:100%;margin-top:5px;border:1px solid #aebfbf;border-radius:7px;background:#f5f8f6;color:#102f3f;padding:11px 6px}.wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;margin:5px 0 12px;font-size:14px}th,td{text-align:right;padding:8px 10px;border-bottom:1px solid #e3ebe9}th{font-size:12px;color:#355360;background:#eef4f1}th:first-child,td:first-child{text-align:left;padding-left:8px;font-weight:650}tr:last-child td{border-bottom:none}.up{color:#096450}.down{color:#9e3b2b}.bars{height:9px;display:flex;overflow:hidden;border-radius:6px;background:#d7dfdc;min-width:80px}.green{background:#148472}.red{background:#c66b53;margin-left:auto}.tag{padding:8px 12px;background:#eff6f3;border-left:3px solid #108071;font-size:14px}h3{font-size:16px;margin:20px 0 4px}footer{margin:21px 4px}a{color:#0a665c}.tight{margin:0 0 4px}summary{cursor:pointer;font-size:15px;font-weight:650}.hint{color:#627379;font-size:12px} @media(max-width:600px){main{padding:10px}section,header{padding:16px}th,td{font-size:13px;padding:7px 8px}p{font-size:15px}.ctrl label{flex:1 0 100%}select{font-size:14px}h2{font-size:21px}} @media print{body{background:white}main{padding:0}section{break-inside:avoid}header{print-color-adjust:exact}th,td{font-size:11px;padding:5px}.wrap{overflow:visible}}
</style><main><header><small>Perseo ETF &nbsp; / &nbsp; F01 &nbsp; / &nbsp; 28 dicembre 2026</small><h1>Quale scelta regge al riesame?</h1><p>BP resta il riferimento. Nessuna famiglia supera entrambi i test sul rendimento mensile netto rispetto a BP nei tre cataloghi. Il confronto più utile da conservare riguarda i pesi dei due ETF.</p></header>
<section><div class="top">01 &nbsp; Verdetto sull’intero periodo</div><h2>Quanto è stabile la scelta del vincitore?</h2>
<div class="wrap"><table><thead><tr><th>Catalogo</th><th>CAGR BP</th><th>MaxDD BP</th><th>DSR BP</th><th>PBO economica</th><th>p White</th><th>p Hansen</th></tr></thead><tbody>
<tr><td>TR</td><td>23,34%</td><td>−27,49%</td><td>92,55%</td><td>82,9%</td><td>0,926</td><td>0,883</td></tr>
<tr><td>USA</td><td>39,16%</td><td>−24,26%</td><td>98,28%</td><td>61,4%</td><td>0,986</td><td>0,970</td></tr>
<tr><td>EU</td><td>11,57%</td><td>−23,81%</td><td>77,97%</td><td>88,6%</td><td>0,947</td><td>0,801</td></tr>
</tbody></table></div><p class="note tight">DSR di BP nell’ipotesi di 1.028 prove indipendenti. La PBO misura quante volte il vincitore interno finisce sotto la mediana esterna su 70 divisioni in otto blocchi. I due valori p riguardano il vantaggio su BP dell’insieme delle strategie, con blocchi medi di sei mesi. Tutti i 348 intervalli simultanei del piano includono zero.</p></section>
<section><div class="top">02 &nbsp; Una domanda per layer</div><h2>Confronto con il controllo della stessa prova</h2>
<div class="ctrl"><label>Domanda<select id="query">@@questions@@</select></label><label>Periodo o scenario<select id="period">@@periods@@</select></label></div>
<p class="tag" id="lead" aria-live="polite"></p><div id="rows"></div>
<p class="note">Le variazioni di CAGR e MaxDD sono in punti percentuali. Un MaxDD positivo nella tabella delle differenze indica un calo meno profondo. La barra mostra, sulle 30 metà della singola area, quante migliorano in entrambi i rapporti (verde), quante hanno esiti misti o pari (grigio) e quante peggiorano in entrambi (rosso).</p>
<details><summary>Come leggere le quattro verifiche</summary><p class="note">Con la regola fissa si cambia solo il componente in esame. Nel trasferimento il ramo modificato eredita le scelte interne del controllo. Nel riesame ogni ramo sceglie separatamente nel proprio passato. L’ultima riga per gruppo misura il cambiamento dovuto alla sola ritaratura. Ogni conto prosegue con cassa, quantità e stato delle uscite propri. Gli scenari di esecuzione applicano gli attriti alle istruzioni già selezionate. Un confronto privo di simulazione resta assente.</p></details></section>
<section><div class="top">03 &nbsp; Risultati assoluti</div><h2>Quanto capitale si è rischiato?</h2>
<div class="ctrl"><label>Catalogo<select id="area"><option>TR</option><option>USA</option><option>EU</option></select></label><label>Esecuzione<select id="scene"><option value="3">Centrale · ritardo 1, limite 10%</option><option value="4">Stress · ritardo 1, limite 1%</option><option value="0">Volume positivo, senza ritardo</option><option value="1">Volume positivo, ritardo 1</option><option value="2">Limite 10%, senza ritardo</option></select></label></div>
<div class="wrap"><table><thead><tr><th>Conto</th><th>CAGR</th><th>MaxDD</th><th>Calmar</th><th>Sortino</th><th>Ordini</th><th>Costi</th></tr></thead><tbody id="levels"></tbody></table></div>
<p class="note" id="valuta"></p><p class="note">I primi tre confronti sui pesi conservano il capitale obiettivo giornaliero del contesto scelto. Quando un solo ETF è attivo resta invariato. Quantità intere, capienza e stop possono cambiare l’esposizione effettiva. Le due prove con cassa lasciano invece inutilizzata la quota esclusa. Le strategie di ingresso compaiono solo nel caso centrale di questa tabella.</p>
<p class="tag">In TR il 50/50 migliora Calmar e Sortino in 24 metà su 30 nel 2020–2023 e soltanto in 3 nel 2024–ottobre 2026. Sull’intero periodo migliora in 54 metà su 90 e scende a 38 nello stress con costi maggiorati e limite dell’1%.</p></section>
<section><div class="top">04 &nbsp; Controlli temporali</div><h2>82 mesi osservati, 57 dopo l’avvio</h2><p>Il ciclo esterno conserva tutti i mesi da gennaio 2020 a ottobre 2026. Dopo 25 mesi iniziali prestabiliti, la selezione usa 24–36 mesi precedenti lasciando fuori l’ultimo. Gli esiti a 21 e 8 sedute entrano a maturazione più un margine di almeno cinque sedute. La CPCV resta diagnostica. In 27 divisioni su 28 include nel training dati successivi ad almeno una parte del test.</p><p>Con il 50/50 su TR, eliminare sei mesi a inizio, centro o fine della sola finestra interna cambia rispettivamente 24, 18 o 17 scelte. Il CAGR varia dal 21,79% al 24,09%. La coppia di controllo varia dal 23,59% al 23,62%.</p><p class="note tight">I controlli su ordini, stime e taglio al mese 48 non hanno rilevato anticipazioni. Rimangono lo storico riutilizzato, le ricostruzioni dei cataloghi e la provenienza parziale di U109, F7 e U76. I 90 panieri condividono titoli e date. Mancano quotazioni denaro/lettera ed eseguiti Trade Republic reali. Risultati simulati prima delle imposte.</p></section>
<footer>Perseo ETF · <a href="https://github.com/AM1975MA/Test/blob/058665ffffc0600958d7b09ac9a0ab9f4505c93b/research/perseo_20261124/et/f01/PIANO.md">Piano F01</a> · <a href="https://github.com/AM1975MA/Test/blob/4fbaba9e24d54121caa672880ee590b24f26017e/research/perseo_20261124/et/f01/README.md">Risultati e fonti</a> · Il pannello funziona anche offline.</footer></main>
<script>
const data=@@data@@, levels=@@levels@@,names=@@names@@,get=id=>document.getElementById(id);
const fmt=(x,n)=>Number(x).toLocaleString('it-IT',{minimumFractionDigits:n,maximumFractionDigits:n}).replace('-','−');
const diff=(x,n)=>'<td class="'+(x>0?'up':x<0?'down':'')+'">'+(x>0?'+':'')+fmt(x,n)+'</td>';
const titles={fisso:'Fissa',trasferito:'Trasferita',riesame:'Ritarata',solo_riesame:'Effetto della sola ritaratura'};
function update(){
let q=get('query').value,p=get('period'),opts=[...p.options];
for(let o of opts)o.disabled=!data.some(r=>r.domanda===q&&r.periodo===o.value);
if(p.selectedOptions[0].disabled)p.value='82';
let subset=data.filter(r=>r.periodo===p.value&&r.domanda===q);
let html='',count=0;
for(let k of Object.keys(titles)){
 let sub=['TR','USA','EU'].map(m=>subset.find(r=>r.regola===k&&r.area===m)).filter(Boolean);
 if(!sub.length)continue;
 if(k==='riesame')count=sub.reduce((t,r)=>t+r.entrambi,0);
 html+='<h3>'+titles[k]+' <span class="hint"> · '+sub[0].metodo+' rispetto a '+sub[0].base+'</span></h3><div class="wrap"><table><thead><tr><th>Area</th><th>Δ CAGR</th><th>Δ MaxDD</th><th>Δ Calmar</th><th>Δ Sortino</th><th>Meglio / peggio</th><th>30 metà</th></tr></thead><tbody>';
 for(let a of sub)html+='<tr><td>'+a.area+'</td>'+diff(a.CAGR,2)+diff(a.maxDD,2)+diff(a.Calmar,3)+diff(a.Sortino,3)+'<td>'+a.entrambi+' / '+a.peggio+'</td><td><div class="bars"><span class="green" style="width:'+100*a.entrambi/30+'%"></span><span class="red" style="width:'+100*a.peggio/30+'%"></span></div></td></tr>';
 html+='</tbody></table></div>';
}
get('lead').textContent=subset.some(r=>r.regola==='riesame')?'Dopo il riesame migliorano sia Calmar sia Sortino in '+count+' metà su 90.':'Per questo scenario sono disponibili solo i confronti riportati qui sotto.';
get('rows').innerHTML=html;
}
function accounts(){
let m=get('area').value,sc=+get('scene').value,html='';
for(let k of Object.keys(names)){
 let a=levels.find(r=>r.area===m&&r.scenario===sc&&r.metodo===k);if(!a)continue;
 html+='<tr><td>'+names[k]+'</td><td>'+fmt(a.CAGR,2)+'%</td><td>'+fmt(a.maxDD,2)+'%</td><td>'+fmt(a.Calmar,3)+'</td><td>'+fmt(a.Sortino,3)+'</td><td>'+a.ordini+'</td><td>'+fmt(a.costi,0)+'</td></tr>';
}
get('levels').innerHTML=html;get('valuta').textContent='Capitale iniziale di 10.000 '+(m==='USA'?'dollari USA':'euro')+'. Costi cumulati nella stessa valuta. La coppia ritarata è il controllo per le prove sui pesi.';
}
for(let id of ['period','query'])get(id).onchange=update;
for(let id of ['scene','area'])get(id).onchange=accounts;update();accounts();
</script></html>"""
cols=['area','periodo','domanda','regola','metodo','base','CAGR','maxDD','Calmar','Sortino','entrambi','peggio']
base=base[base.metodo.isin(labels)&((base.scenario==3)|base.metodo.str.endswith('_R')|base.metodo.eq('BP'))]
levels=base[['area','scenario','metodo',*cols[6:10],'ordini','costi']].to_dict('records')
# BP per tutti gli stress è anche COPPIA_F.
for rec in pd.read_csv(Q/'conti.csv').query("gruppo=='FULL' and metodo=='COPPIA_F' and scenario!=3")[['area','scenario','metodo',*cols[6:10],'ordini','costi']].to_dict('records'):levels.append(dict(rec,metodo='BP'))
result=ht.replace('@@questions@@',options(titoli)).replace('@@periods@@',options(scopes)).replace('@@names@@',json.dumps(labels,ensure_ascii=False)).replace('@@levels@@',json.dumps(levels,allow_nan=False)).replace('@@data@@',data[data.domanda.isin(titoli)][cols].to_json(orient='records',double_precision=8))
(root/'Perseo_F01_layer.html').write_text(result)
