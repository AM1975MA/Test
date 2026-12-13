<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Perseo · Previsioni mensili per gli ETF</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f3ee;color:#192f36;font:16px/1.48 system-ui,sans-serif}
main{width:min(980px,96%);margin:28px auto}h1,h2,p{margin:0 0 .6em}h1{font-size:clamp(26px,4.2vw,44px);line-height:1.13;letter-spacing:-.04em}h2{font-size:21px;letter-spacing:-.03em}header{padding:10px 12px}
small,.muted,label{font-size:14px;color:#49616a}.label{font-size:12px;letter-spacing:.13em;color:#016657;font-weight:bold}
section{padding:clamp(13px,3vw,26px);background:white;border:1px solid #dfe3dd;border-radius:14px;margin:12px 0}
.controls,.stats,.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
select{display:block;width:100%;margin-top:4px;padding:10px 6px;font:inherit;color:#132c36;background:white;border:1px solid #b1c2c2;border-radius:6px}
.stats{grid-template-columns:repeat(4,1fr);margin:18px 0 0}.stats div{padding:10px 8px;border-top:2px solid #c6d6d3}.stats b{font-size:clamp(20px,3vw,27px);display:block;letter-spacing:-.04em}
svg{display:block;width:100%;height:auto}.legend{display:flex;flex-wrap:wrap;gap:14px;font-size:14px;margin:8px 0}label{font-weight:600}
table{width:100%;font-size:15px;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:right;border-bottom:1px solid #e4e9e9;padding:9px 5px}th:first-child,td:first-child{text-align:left}th{font-size:13px}td{font-weight:600}.up{color:#006d59}.down{color:#ab391c}tr.mark{background:#edf4f1}
button{color:#174a60;background:transparent;border:0;text-align:left;padding:0;cursor:pointer;font:inherit;text-decoration:underline;text-underline-offset:3px}
footer{padding:0 12px 30px;font-size:14px;color:#4b6067}#summary{border-left:3px solid #007264;padding-left:13px}#legend b{margin-right:5px}
@media(max-width:680px){main{margin:10px auto}.stats{grid-template-columns:1fr 1fr}.grid{grid-template-columns:1fr}td,th{font-size:12.5px;padding:8px 3px}select{font-size:14px}.stats div{padding:5px 0}h2{font-size:18px}}
</style>
<main><header><p class="label">PERSEO &nbsp; / &nbsp; HF01 &nbsp; · &nbsp; 13 DIC 2026</p>
<h1>Quali previsioni aiutano a scegliere gli ETF?</h1>
<p id="summary"><b>Nessuna delle 15 varianti supera i criteri sui tre panieri.</b> Il confronto misura l’effetto delle previsioni sul patrimonio e sulla graduatoria mensile degli ETF.</p></header>
<section><div class="controls">
<label>Modello<select id="model"><option value="exa">EXAONE Finance</option><option value="large">Toto 2,5B</option><option value="chr">Chronos-2 Synth</option><option value="toto">Toto 313M</option><option value="mix">Tre principali</option></select></label>
<label>Uso della previsione<select id="mode"><option value="">Diretto</option><option value="T2">Variabili in T2</option><option value="R01">Variabili in R01</option></select></label>
<label>Paniere<select id="market"><option>USA</option><option>EU</option><option value="TR">Trade Republic</option></select></label>
<label>Simulazione<select id="case"><option value="base">Costi base</option><option value="cost">Costi alti</option><option value="lag">Ritardo</option><option value="joint">Stress congiunto</option></select></label>
</div><div class="stats" id="stats"></div>
<div class="legend" id="legend"></div>
<svg id="chart" role="img" aria-label="Patrimonio mensile dei percorsi con valore iniziale 100"></svg>
<p class="muted" id="detail"></p>
</section>
<section><h2 id="heading"></h2><p class="muted">Scarto del CAGR in punti percentuali annui. Seleziona un nome per vederne il percorso.</p><table><thead><tr><th>Previsione</th><th>USA</th><th>EU</th><th>TR</th></tr></thead><tbody id="matrix"></tbody></table>
<p class="muted" style="margin-top:12px">Il confronto diretto usa UNICA. Ogni modello arricchito è confrontato con la propria versione originale. I tre principali sono EXAONE, Toto 2,5B e Chronos.</p></section>
<div class="grid"><section><h2>Graduatoria dei primi dieci</h2><p id="rank"></p><small>IC medio di Spearman tra punteggio ed esito del mese, da −1 a +1. I segnali sono gli stessi nei quattro scenari.</small></section>
<section><h2>Robustezza del confronto</h2><p id="bands"></p><small>Intervalli simultanei al 95% su 58 mesi, blocchi di sei mesi. La verifica D2 mantiene ferme le previsioni e cambia i dati di esecuzione.</small></section></div>
<footer>Dal 3 gennaio 2022 al 2 novembre 2026. Patrimonio su base 100, a prezzi di apertura, al netto dei costi simulati e prima delle imposte. USD per USA, EUR per EU e TR. I cali massimi sono misurati su aperture giornaliere. In base si applicano 15 pb per lato più 1 per ordine, con costi alti 30 pb più 1. Il ritardo è di una seduta in più. Lo stress congiunto include anche 10 pb ulteriori sugli stop. Ricerca retrospettiva su prezzi storici. Distribuzioni, cambio e composizione storica dei panieri non sono certificati. Nessun aggiornamento operativo.</footer></main>
<script>
const data=DATA_HERE;
const $=id=>document.getElementById(id),fmt=(x,n=2)=>x.toFixed(n).replace('.',','),diff=x=>Math.abs(x)<.005?'0,00':(x>0?'+':'')+fmt(x),cc=x=>x>.005?'up':x<-.005?'down':'';
function draw(){
 const m=$('market').value,sc=$('case').value,f=$('mode').value,model=$('model').value,ref=f||'UNICA',arm=k=>f?f+'_'+k:k, get=(a,mm=m)=>data[mm+'_'+sc+'_'+a],z=get(arm(model)),r=get(ref);
 const table=[['CAGR netto',fmt(z[0])+'%'],['Scarto da '+ref,diff(z[0]-r[0])+' pp'],['Calo massimo',fmt(z[1])+'%'],['Mesi con cambio',z[2]+' / 58']];
 $('stats').innerHTML=table.map(([k,v])=>'<div><small>'+k+'</small><b>'+v+'</b></div>').join('');
 let lines=[['UNICA',get('UNICA')[3],'#263d55'],...(f?[[ref,r[3],'#b4620e']]:[]),[(f?f+' + ':'')+$('model').selectedOptions[0].text,z[3],'#007f75']];
 $('legend').innerHTML=lines.map(([k,v,c])=>'<span style="color:'+c+'"><b>━</b>'+k+'</span>').join('');
 let vals=lines.flatMap(a=>a[1]),lo=Math.floor(Math.min(...vals)/25)*25,hi=Math.ceil(Math.max(...vals)/25)*25;
 const w=Math.max(316,$('chart').clientWidth),h=w<530?216:275,x=i=>36+(w-50)*i/58,y=v=>h-29-(v-lo)/(hi-lo)*(h-43);
 let svg='';
 for(let i=0;i<5;i++){let v=lo+(hi-lo)*i/4;svg+='<path stroke="#dee6e6" d="M36 '+y(v)+' H'+(w-12)+'"/><text fill="#50636c" font-size="11" x="30" text-anchor="end" y="'+(y(v)+4)+'">'+fmt(v,0)+'</text>'}
 for(let i=0;i<5;i++)svg+='<text x="'+x(i*12)+'" y="'+(h-7)+'" text-anchor="middle" fill="#50636c" font-size="11">'+(2022+i)+'</text>';
 lines.forEach(([n,v,c],i)=>{svg+='<polyline fill="none" stroke="'+c+'" stroke-width="'+(i===lines.length-1?2.7:1.8)+'" '+(i===0?'stroke-dasharray="5 3"':'')+' points="'+v.map((a,j)=>[x(j),y(a)].join(',')).join(' ')+'"/>'});
 $('chart').setAttribute('viewBox','0 0 '+w+' '+h);$('chart').innerHTML=svg;
 $('detail').textContent='Da 100 a '+fmt(z[3][58])+' per la variante e a '+fmt(r[3][58])+' per '+ref+'. Lo scarto annuo rispetto a UNICA è '+diff(z[0]-get('UNICA')[0])+' pp.';
 $('heading').textContent='Confronto con '+ref+' sui tre panieri';
 $('matrix').innerHTML=[...$('model').options].map(o=>'<tr class="'+(o.value===model?'mark':'')+'"><td><button data-key="'+o.value+'">'+o.text+'</button></td>'+['USA','EU','TR'].map(v=>{let d=get(arm(o.value),v)[0]-get(ref,v)[0];return '<td class="'+cc(d)+'">'+diff(d)+'</td>'}).join('')+'</tr>').join('');
 $('rank').textContent='Su '+({USA:57,EU:58,TR:51})[m]+' mesi valutabili, IC '+fmt(z[6],3)+' fino al piano F7 successivo e '+fmt(z[7],3)+' fino al piano mensile successivo.';
 $('bands').textContent='Con i prezzi D2 lo scarto da '+ref+' è '+diff(z[4]-r[4])+' pp di CAGR. '+(z[5]?'In base, la differenza di crescita logaritmica annualizzata ha un intervallo da '+fmt(z[5][0])+' a '+fmt(z[5][1])+' pp.':'In base la differenza ha dispersione nulla.');
}
document.querySelectorAll('select').forEach(e=>e.onchange=draw);$('matrix').onclick=e=>{if(e.target.dataset.key){$('model').value=e.target.dataset.key;draw()}};
window.onresize=draw;draw();
</script></html>
