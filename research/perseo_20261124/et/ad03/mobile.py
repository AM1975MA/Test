"""Build the separate, offline mobile reader from archived aggregate data."""
from report import observations,get,M
from pathlib import Path
import pandas as pd,sys,json
def rows(a):return json.loads(a.to_json(orient='records',double_precision=10))
q=observations()
ac=pd.concat([get('accounts'),get('b_accounts')])
data={'plans':rows(q[['month','market','date','fav','other','Prudente','path_p','path_pcash','path_votes','E14','Solo','Cassa','Solo_low','E14_low','Cassa_low','stress']]),
      'accounts':rows(ac.query('year==2022')[['market','rule','scenario','cagr','mdd','orders']]),
      'errors':rows(get('skill').query('label!="total"')[['market','label','model','brier']])}
html="""<!doctype html>
<html lang="it"><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Perseo · Quanto vale il secondo ETF?</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;background:#f4f4ef;color:#142e38;font:16px/1.48 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main,header>div{max-width:920px;margin:auto;padding:20px}header{background:#102e3a;color:#fff}header>div{padding-block:32px}
h1,h2,p{margin:0 0 12px}h1{font:500 clamp(31px,5vw,47px)/1.08 Georgia,serif;letter-spacing:-.02em;max-width:620px}
h2{font-size:21px;line-height:1.23}header p{max-width:700px;color:#d7e6e9}
.tag{color:#267668;letter-spacing:.11em;text-transform:uppercase;font-size:12px;font-weight:750;margin-bottom:12px}
header .tag{color:#9edfd1}section{background:white;border:1px solid #dfe5df;border-radius:12px;padding:20px;margin:16px 0}
.note,small{font-size:14px;color:#48616b}nav{display:flex;gap:6px;position:sticky;top:0;background:#f4f4ef;z-index:1;padding:9px 0}
button,select{background:#fff;font:inherit;color:#133440;font-size:15px;font-weight:650;border:1px solid #b0c3c2;padding:10px 12px;border-radius:8px;max-width:100%}
button{flex:1;cursor:pointer}button[aria-pressed=true]{background:#154c50;color:white}select{margin:5px 0 10px}
table{width:100%;border-collapse:collapse;font-size:15px;margin-bottom:12px}td,th{padding:9px 4px;border-bottom:1px solid #e6eceb;text-align:right}th{font-size:13px;color:#536871}
td:first-child,th:first-child{text-align:left}tr.pair{background:#e8f4ef;font-weight:700}
.pos{color:#006452}.neg{color:#9f3c1a}.chart{margin:18px 0}
.bar{margin:14px 0}.bar>div:first-child{display:flex;justify-content:space-between;font-size:15px;gap:5px}
.track{height:12px;background:linear-gradient(to right,#eef1f0 49.8%,#48616b 49.8%,#48616b 50.2%,#eef1f0 50.2%);border-radius:3px;position:relative;margin:5px 0}
i{position:absolute;height:100%;background:#167766;border-radius:2px}i.loss{background:#bb5630}
summary{cursor:pointer;padding:12px 0;font-weight:650}details{border-bottom:1px solid #dde4de;font-size:14px}details p{margin:0 0 10px}summary span{float:right}a{color:#13665b}
footer{padding:6px 0 32px}.info{background:#e0ede6;border-left:4px solid #227666;padding:12px;font-size:15px;margin:14px 0}
@media(max-width:520px){main{padding:8px 11px}section{padding:15px 12px}header>div{padding:24px 16px}
td,th{padding:8px 3px;font-size:13px}button{padding:10px 4px;font-size:14px}body{font-size:15px}.bar>div:first-child{font-size:14px}}
</style>
<header><div><div class="tag">Perseo &nbsp; / &nbsp; AD03 + AD03B &nbsp; · &nbsp; 16 dic 2026</div>
<h1>Quando conviene il secondo ETF?</h1>
<p>In media la coppia E14 supera il favorito con una quota in cassa e rende meno del solo favorito. Nei piani in cui il favorito scende oltre il 5%, la cassa attenua di più la perdita media al minimo. Le previsioni non distinguono i due casi con sufficiente affidabilità.</p>
<small style="color:#a7d6c9">Gennaio 2022 – ottobre 2026 &nbsp; · &nbsp; 58 piani per paniere</small></div></header>
<main><nav><button data-m="USA" aria-pressed="true">USA</button><button data-m="EU" aria-pressed="false">Europa</button><button data-m="TR" aria-pressed="false">TR</button></nav>
<noscript><h2>Scelte del modello prudente</h2><table><tr><th>Paniere</th><th>Corrette</th><th>Δ CAGR</th><th>Δ calo max</th></tr><tr><td>USA</td><td>3 su 6</td><td>+1,46 pp</td><td>−6,94 pp</td></tr><tr><td>Europa</td><td>2 su 4</td><td>−0,21 pp</td><td>≈ 0 pp</td></tr><tr><td>TR</td><td>1 su 2</td><td>+0,24 pp</td><td>≈ 0 pp</td></tr></table>Scarti rispetto alla coppia E14. Per consultare i singoli piani apri questo file in un browser con JavaScript.<style>nav,section{display:none}</style></noscript>
<section><div class="tag" id="sample"></div><h2>Quanto ha aggiunto la coppia?</h2>
<p>Ogni prova riparte dal medesimo conto all'inizio del piano. “Solo” concentra la quota sul favorito. “Cassa” lascia liquida la quota del secondo ETF.</p>
<label for="subset">Piani da esaminare</label><br><select id="subset"><option value="all">Tutti i piani</option><option value="loss">Il favorito scende oltre il 5%</option><option value="rest">Altri piani</option></select>
<div id="delta" aria-live="polite"></div><p class="note">Differenze medie in punti percentuali di rendimento semplice. Il minimo è la peggiore variazione dall'inizio del piano alle aperture. Il filtro del −5% usa gli esiti e serve solo per la diagnosi.</p>
</section>
<section><div class="tag">02 / Conti autonomi</div><h2>Rendimento e perdite dal picco</h2>
<label for="scenario">Scenario di esecuzione</label><br><select id="scenario"><option value="base">Costi ordinari</option><option value="cost">Costi doppi per lato</option><option value="lag">Ritardo di una seduta</option><option value="joint">Costi, ritardo e slittamento</option><option value="intere">Quote intere</option><option value="no_primo_stop">Senza stop iniziale</option></select>
<div id="ledger"></div><div class="info" id="monitor"></div><p class="note">CAGR annuo composto e calo massimo alle aperture, al netto degli attriti simulati, prima delle imposte. Prudente alterna E14 e Solo. La prova aggiuntiva alterna E14 e Cassa. Ogni conto mantiene i propri saldi.</p></section>
<section><div class="tag">03 / Capacità predittiva</div><h2>Il percorso migliora la previsione?</h2><p>Errore di Brier. Valori più bassi indicano probabilità più vicine agli esiti. La prima colonna misura la previsione un confronto con Solo, la seconda con Cassa.</p><div id="quality"></div>
<p class="note">Base usa pesi, andamento, volatilità e correlazione. Percorso aggiunge regolarità, efficienza del movimento e comportamento del secondo ETF nei ribassi del favorito. Tutte le bande simultanee al 95% sul vantaggio di Brier includono lo zero.</p></section>
<section><div class="tag">04 / Ispezione dei piani</div><h2>Decisioni ed esiti</h2><label for="which">Mostra i piani</label><br><select id="which"><option value="prud">Prudente sceglie Solo</option><option value="cash">AD03B sceglie Cassa</option><option value="all">Tutti i 58 piani</option></select>
<div id="plans"></div><p class="note" style="margin-top:16px">Il numero accanto al mese misura il vantaggio della scelta alternativa sulla coppia nel singolo piano. Nei 58 piani completi si mostra Solo rispetto a E14. Espandi una riga per controllare previsioni e risultati.</p></section>
<footer class="note"><b>Esito della ricerca</b><p>UNICA resta il riferimento. E14 rimane in osservazione. Dati storici D2 già esaminati. I test su mesi comuni e le 1.000 estrazioni casuali non sostituiscono una conferma su dati nuovi.</p>
<a href="https://github.com/AM1975MA/Test/tree/a907f6e86631acff81f7c15fdf104e9af58e86f0/research/perseo_20261124/et/ad03">Codice, previsioni e risultati su Test</a></footer></main>
<script>
const data=__DATA__, id=s=>document.getElementById(s);
let m="USA";
const names={USA:"USA",EU:"Europa",TR:"Trade Republic"}, fmt=(x,k=2)=>x.toLocaleString("it-IT",{maximumFractionDigits:k,minimumFractionDigits:k}),pct=x=>fmt(100*x)+"%",pp=x=>(x>0?"+":"")+fmt(100*x)+" pp",tone=x=>x<0?"neg":"pos";
const table=(cols,rows)=>"<table><thead><tr>"+cols.map(x=>"<th>"+x+"</th>").join("")+"</tr></thead><tbody>"+rows.map(row=>'<tr class="'+(row[0]==="Coppia E14"||row[0]==="Percorso"?"pair":"")+'">'+row.map(x=>"<td>"+x+"</td>").join("")+"</tr>").join("")+"</tbody></table>";
const bars=(label,v)=>{let w=Math.min(50,Math.abs(v)*1600);return '<div class="bar"><div>'+label+'<b class="'+tone(v)+'">'+pp(v)+'</b></div><div class="track"><i class="'+(v<0?"loss":"")+'" style="width:'+w+'%;left:'+(v<0?50-w:50)+'%"></i></div></div>'};
function draw(){
 const all=data.plans.filter(p=>p.market===m),sub=id("subset").value;
 const a=all.filter(p=>sub==="all"||p.stress===(sub==="loss"));
 const mean=(key,vs)=>a.reduce((s,p)=>s+p[key]-p[vs],0)/a.length;
 id("sample").textContent="01 / "+names[m]+" · "+a.length+" piani";
 id("delta").innerHTML=bars("Saldo di E14 rispetto a Solo",mean("E14","Solo"))+bars("Saldo di E14 rispetto a Cassa",mean("E14","Cassa"))+bars("Minimo di E14 rispetto a Solo",mean("E14_low","Solo_low"))+bars("Minimo di E14 rispetto a Cassa",mean("E14_low","Cassa_low"));
 let acc=data.accounts.filter(p=>p.market===m&&p.scenario===id("scenario").value);
 let rules={E14:"Coppia E14",Prudente:"Prudente",B_Path:"E14 o Cassa",Solo:"Solo",Cassa:"Cassa","90_10":"90 / 10","50_50":"50 / 50",UNICA:"UNICA"};
 id("ledger").innerHTML=table(["Regola","CAGR","Calo max","Ordini"],Object.entries(rules).map(([k,n])=>{let b=acc.find(p=>p.rule===k);return [n,pct(b.cagr),pct(b.mdd),b.orders]}));
 const metric=k=>acc.find(p=>p.rule===k);
 const p=all.filter(t=>t.Prudente),c=all.filter(t=>t.path_pcash<.5);
 id("monitor").innerHTML="Scarto di CAGR rispetto a E14 nello scenario selezionato<br><b>Prudente "+pp(metric("Prudente").cagr-metric("E14").cagr)+"</b> · "+p.length+" esclusioni<br><b>E14 o Cassa "+pp(metric("B_Path").cagr-metric("E14").cagr)+"</b> · "+c.length+" esclusioni";
 let err=data.errors.filter(p=>p.market===m);
 id("quality").innerHTML=table(["Modello","vs Solo","vs Cassa"],Object.entries({Path:"Percorso",Base:"Base",Freq:"Frequenza locale",Fair:"50% fisso"}).map(([k,n])=>[n,...["win","cashwin"].map(l=>fmt(err.find(p=>p.label===l&&p.model===k).brier,4))]));
 let w=id("which").value,alt=w==="cash"?"Cassa":"Solo",s=all.filter(p=>w==="all"||(w==="prud"?p.Prudente:p.path_pcash<.5));
 id("plans").innerHTML='<p class="info">'+s.length+' piani · '+alt+' batte la coppia in '+s.filter(p=>p[alt]>p.E14+1e-10).length+' casi.</p>'+s.map(p=>{
 let d=p[alt]-p.E14;
 return '<details><summary>'+p.month+' <span class="'+tone(d)+'">'+pp(d)+'</span></summary><p><b>'+p.fav+' / '+p.other+'</b><br>Probabilità stimata che la coppia batta Solo '+pct(p.path_p)+', che batta Cassa '+pct(p.path_pcash)+'.</p><p>'+p.path_votes+' ristime su 500 a favore di Solo. Prudente sceglie '+(p.Prudente?'Solo':'E14')+'. AD03B sceglie '+(p.path_pcash<.5?'Cassa':'E14')+'.</p>'+table(["Piano","Saldo","Minimo"],["E14","Solo","Cassa"].map(k=>[k,pct(p[k]),pct(p[k+"_low"])]))+'</details>'
 }).join("");
}
document.querySelectorAll("button").forEach(b=>b.onclick=()=>{m=b.dataset.m;document.querySelectorAll("button").forEach(t=>t.setAttribute("aria-pressed",String(t===b)));draw()});
document.querySelectorAll("select").forEach(s=>s.onchange=draw);draw();
</script></html>"""
Path(sys.argv[1]).write_text(html.replace('__DATA__',json.dumps(data,separators=(',',':'),allow_nan=False).replace('</','<\\/')))
