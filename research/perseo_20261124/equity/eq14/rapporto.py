from pathlib import Path
import pandas as pd,numpy as np,json
R=Path('eq14')
d=pd.read_csv(R/'cataloghi.csv')
def read(t):return pd.concat([pd.read_csv(R/(t+s+'.csv')) for s in ['base','auto']])
v=read('Vol');v.to_csv(R/'volumi.csv',index=False)
i=read('Italia')
b=pd.read_csv(R/'panieri.csv')
x=pd.concat([d,i.assign(area='IT'),v.assign(area='VOL'),b.assign(area='M')],ignore_index=True)
c=pd.read_csv(R/'concordanza.csv')
j=x[['area','fase','scenario','cagr','dd','sharpe','finale','ordini']].to_json(orient='records')
series=pd.read_csv(R/'mesi.csv')
s={m:{k:np.round(a.capitale.values,2).tolist() for k,a in g.groupby('fase')} for m,g in series.groupby('area')}
page="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · EQ14</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f7f2;color:#132e35;font:16px/1.48 system-ui,sans-serif}main{max-width:980px;padding:24px 4%;margin:auto}header{border-top:5px solid #08786d;padding:18px 0 8px}small,footer{font-size:13px;color:#496168}h1{font:500 clamp(31px,5.2vw,52px)/1.08 Georgia,serif;letter-spacing:-.03em;margin:12px 0}h2{font-size:21px;margin:26px 0 10px}p{max-width:78ch;margin:9px 0 15px}strong{color:#006f62}select{font:inherit;background:white;color:inherit;border:1px solid #799694;padding:9px;border-radius:6px;max-width:100%}label{display:inline-grid;gap:4px;margin:4px 12px 7px 0;font-size:14px;font-weight:600}.panel{background:white;border:1px solid #d5dfda;border-radius:10px;padding:15px;margin-top:8px}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:14px}td,th{padding:9px 7px;text-align:right;white-space:nowrap;border-bottom:1px solid #dee5e1}th,td:first-child{text-align:left}th:not(:first-child){text-align:right}td:first-child,th:first-child{position:sticky;left:0;background:#fff;white-space:normal;min-width:145px}tr.hi td{background:#e2f2eb;font-weight:600}tr.sep td{border-top:2px solid #859e9b}td b{display:block;width:100%;height:4px;border-radius:2px;margin-top:4px}svg{display:block;width:100%}summary{cursor:pointer;font-weight:600}details{margin-top:16px}footer{margin-top:28px;padding-top:12px;border-top:1px solid #b9c9c6}#key{display:flex;flex-wrap:wrap;gap:6px 15px;font-size:13px}#key span{border-bottom:3px solid}a{color:inherit}@media(max-width:600px){main{padding:16px 3%}.panel{padding:9px}td,th{padding:8px 5px}label,select{width:100%}td:first-child,th:first-child{min-width:128px}body{font-size:15px}}
</style>
<main><header><small>PERSEO ETF　 /　 EQ14　 /　 23 DIC 2026</small><h1>Da dove viene il rendimento di X?</h1>
<p>Abbiamo ricostruito <strong>246 coppie mensili su 246</strong> e le 23 revisioni di Trade Republic. Per ricostruire la scelta su TR servono le posizioni U90. Una fonte USA più ampia offre una seconda strada da verificare.</p></header>
<div class="panel"><label>Conto<select id="market"><option value="P">TR · prudente</option><option value="M">TR · mediana di 90 panieri</option><option value="IT">TR · prudente dal 2022</option><option value="VOL">TR · volume positivo</option><option value="TR">TR · frazionario</option><option value="USA">USA · frazionario</option><option value="EU">EU · frazionario</option></select></label>
<label>Scenario<select id="stress"><option value="base">Costi base</option><option value="costo">30 punti base per lato</option><option value="ritardo">Ritardo di una seduta</option><option value="congiunto">Stress congiunto</option></select></label>
<p id="note"></p>
<div id="plot"><div id="key"></div><svg id="chart" role="img" aria-label="Capitale alle aperture mensili, da gennaio 2020 a novembre 2026" viewBox="0 0 760 258"></svg></div>
<div class="scroll"><table><thead><tr><th>Configurazione</th><th>CAGR</th><th>Calo max</th><th>Sharpe</th><th>Capitale</th><th>Ordini</th></tr></thead><tbody id="grid"></tbody></table></div>
<small>La barra mostra il CAGR su una scala comune alla tabella visibile. Calo massimo alle aperture, espresso in valore assoluto. Capitale iniziale 10.000 in euro, dollari negli USA.</small></div>
<h2>Quali leader USA usare?</h2><p>Con le graduatorie storiche di 149 ETF USA e gli equivalenti del catalogo TR, il conto prudente a pesi uguali rende il <strong>16,92%</strong> contro il 3,84% con i 76 USA regionali. La versione a 149 supera U109 in 85 dei 90 panieri. Sul catalogo intero soffre un calo massimo del 36,86% contro il 30,85% di U109. Il confronto usa graduatorie archiviate e resta esplorativo.</p><h2>Il contributo delle sostituzioni e delle difese</h2>
<p>A pesi uguali, selezionare i primi due ETF della graduatoria storica regionale produce il 6,17% annuo sul conto prudente. La coppia U109 raggiunge il 15,29%. F7 sostituisce un titolo in tre mesi e porta il rendimento al 14,75%, con un calo massimo inferiore di 5,38 punti.</p>
<p>Le revisioni portano X dal 18,96% al 22,05%. Il confronto migliora in 83 dei 90 panieri, che condividono titoli e mesi. Togliendo i tre mesi più favorevoli il contributo logaritmico delle revisioni diventa negativo. Gli intervalli simultanei sul conto prudente includono lo zero.</p>
<details open><summary>Come leggere le righe</summary><p>Le prime righe confrontano selezioni alternative con due quote uguali. Il ramo autonomo riparte dai pannelli U19. I rami storici usano i ranghi U76 archiviati. Le due prove di equivalenza usano come fonte 76 o 149 ETF USA e mantengono lo stesso catalogo locale.</p>
<p>La scelta regionale U91 e la trasmissione U108 sono passaggi distinti. U109 usa le posizioni U90 in USA e TR, i piani precedenti in EU. Da F7 in poi si aggiungono ripartizione dinamica, riserva e gestione delle posizioni, difese del conto, avvisi settimanali e infine le revisioni TR. Il ramo X autonomo è un confronto separato.</p></details>
<details><summary>Copertura e limiti</summary><p>Le 210 assegnazioni di X su TR risultano successive o contemporanee alla data di quotazione riportata. Due sono prive di apertura rettificata alla data del piano. Mancano gli elenchi storici del broker per singolo ISIN. Le quotazioni Xetra sono approssimazioni. Il servizio italiano ha debuttato il <a href="https://assets.ctfassets.net/vkizfq3pbtzc/7bboSAhP0NLnvhZCp0UrMM/96c42ce3b3dcdef643a769704c54fcf4/2021-12-16_Trade_Republic_Press_Release_Trade_Republic_launches_in_Italy.pdf">16 dicembre 2021</a>.</p><p>Il caso base applica 15 punti base per lato, un’unità per ordine e altri 10 punti base sugli stop. Stress congiunto con 30 punti base, un’apertura di ritardo e 20 punti base sugli stop. Su P si applicano anche margine di cassa, vincoli e costi di volume. Fisco escluso.</p></details>
<footer>02.01.2020 – 02.11.2026 · Studio retrospettivo su cataloghi ricostruiti. UNICA resta il riferimento. Nessun ordine reale.</footer></main>
<script>
const data=DATA,paths=SERIES,$=id=>document.getElementById(id),num=(x,n=2)=>x==null?'—':x.toLocaleString('it-IT',{minimumFractionDigits:n,maximumFractionDigits:n}),pct=x=>num(100*x)+'%';
const labels={AL:'Graduatoria autonoma',AP:'Autonoma + equivalenti',AF:'Autonoma + F7',AX:'X autonoma mensile',HL:'Graduatoria storica',HP:'Equivalenti USA 76',H149:'Equivalenti USA 149',REG:'Selezione regionale U91',U108:'Trasferimento U108',U109:'Prima coppia U109',F7:'F7 a pesi uguali',DIN:'Pesi dinamici iniziali',PESI:'Con riserva e gestione',DIF:'Con difese del conto',XM:'X mensile con avvisi',X:'X completa'};
function render(){
let m=$('market').value,t=$('stress').value,rows=data.filter(x=>x.area==m&&x.scenario==t),mx=Math.max(...rows.map(x=>Math.abs(x.cagr)));
$('note').textContent=({P:'Quote intere, aperture Xetra, limiti di volume e cassa. 82 mesi.',M:'Mediane separate dei 90 panieri sovrapposti. Il capitale e gli ordini sono omessi.',IT:'Nuovo capitale dal 3 gennaio 2022. Restano 58 mesi e le stime pregresse.',VOL:'Verifica a posteriori che impedisce gli scambi nei giorni privi di volume positivo.'})[m]||'Prezzi rettificati e quote frazionarie, senza limiti di volume. 82 mesi.';
$('grid').innerHTML=Object.keys(labels).map(k=>{let x=rows.find(y=>y.fase==k);if(!x)return '';return '<tr class="'+(['U109','XM','X'].includes(k)?'hi':k=='HL'||k=='F7'?'sep':'')+'"><td>'+labels[k]+'</td><td>'+pct(x.cagr)+'<b style="width:'+100*Math.abs(x.cagr)/mx+'%;background:'+(x.cagr<0?'#b05335':'#008774')+'"></b></td><td>'+pct(x.dd)+'</td><td>'+num(x.sharpe)+'</td><td>'+num(x.finale,0)+'</td><td>'+num(x.ordini,0)+'</td></tr>'}).join('');
let p=paths[m];$('plot').hidden=!p||t!='base';if($('plot').hidden)return;
let colors={AX:'#9c4a26',U109:'#6883ac',XM:'#23313d',X:'#008774'},top=Math.ceil(Math.max(...Object.keys(colors).flatMap(k=>p[k]))/4000)*4000,xx=i=>65+680*i/82,yy=v=>225-208*v/top,svg='',key='';
for(let j=0;j<=4;j++){let v=j*top/4,y=yy(v);svg+='<path stroke="#dce6e5" d="M65 '+y+'H745"/><text x="58" y="'+(y+5)+'" text-anchor="end">'+num(v,0)+'</text>'}
for(let j=0;j<7;j++)svg+='<text x="'+xx(j*12)+'" y="249" text-anchor="middle">'+(2020+j)+'</text>';
for(let [k,col] of Object.entries(colors)){key+='<span style="border-color:'+col+'">'+labels[k]+'</span>';svg+='<polyline stroke-width="'+(k=='X'?3:2)+'" fill="none" stroke="'+col+'" points="'+p[k].map((v,j)=>xx(j)+','+yy(v)).join(' ')+'"/>'}
$('chart').innerHTML=svg;$('key').innerHTML=key}
$('market').onchange=$('stress').onchange=render;render()
</script></html>"""
Path('../Perseo_EQ14.html').write_text(page.replace('DATA,paths=SERIES',j+',paths='+json.dumps(s)))
