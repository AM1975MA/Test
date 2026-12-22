from pathlib import Path
import pandas as pd,json
out=Path('eq03')
def read(name):return pd.read_csv(out/(name+'.csv'))
def rows(df,fields):
    return json.loads(df[fields.split()].to_json(orient='values',double_precision=8))
tables={}
f=read('coppie_precedenti').rename(columns={'realized':'result'})
tables['EQ02']=rows(f,'date ticker T C M result')
f=read('scelte')
for key in ('B','T','C','M','TC','TM','CM','TCM','TCMH'):
    tables[key]=rows(f[f.model==key],'date ticker T C M result')
cal=rows(read('calendario'),'date end avg M')
g=read('graduatorie')
table=rows(g,'model k period mean median win_months months')
page="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EQ03 · Regimi e azioni USA</title>
<style>
*{box-sizing:border-box}body{background:#f1f5f6;color:#122e41;margin:auto;max-width:980px;padding:22px;font:16px/1.48 system-ui,sans-serif}
article,header{padding:clamp(16px,3vw,30px);background:white;border-radius:16px;margin-bottom:16px}
header{background:#102e42;color:#fff}h1{font-size:clamp(26px,4.2vw,40px);margin:10px 0;line-height:1.13;letter-spacing:-.03em}
h2{font-size:21px;margin:0 0 8px}p{margin:8px 0}header small{color:#8fddca;letter-spacing:.11em}
label{display:inline-block;font-size:14px;margin:0 12px 10px 0}select{font:inherit;background:#f3f8f8;border:1px solid #8a9da7;border-radius:5px;padding:6px;max-width:100%}
td,th{text-align:right;font-size:14px;border-bottom:1px solid #e3eaed;padding:7px 5px;white-space:nowrap}td:first-child,th:first-child{text-align:left}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th{font-weight:550;color:#556b77}
small,footer{font-size:13px;color:#405966}b{font-weight:670}#cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:7px;margin:12px 0}
#cards div{background:#edf5f5;padding:11px;border-radius:9px}#cards b{display:block;font-size:21px}
.up,.down,.flat{padding:2px 6px;font-weight:650;border-radius:4px;display:inline-block}
.up{color:#00634e;background:#d8f4e9}.down{color:#9e3821;background:#ffe5dd}.flat{color:#544a2e;background:#f9f0ce}
.pos{color:#00634e}.neg{color:#9e3821}.scroll{overflow:auto}#hist td{font-size:13px}
@media(max-width:540px){body{padding:8px}td,th{font-size:12px;padding:6px 3px}#hist td{font-size:12px}#cards b{font-size:18px}}
</style>
<header><small>PERSEO &nbsp; / &nbsp; EQ03 &nbsp; / &nbsp; AZIONI USA</small><h1>Quando il trend cambia segno</h1>
<p>34 decisioni mensili · 1.000 azioni · gennaio 2024 – 2 novembre 2026</p>
<p>Il gruppo migliora leggermente la stima del verso. Usare tutti e tre i regimi migliora le prime due scelte rispetto alla base, ma peggiora le prime dieci.</p></header>
<article><h2>Quali segnali erano visibili?</h2>
<p>Un titolo, il suo gruppo o SPY sono in rialzo se entrambi i rendimenti passati a 21 e 63 sedute sono positivi. Due segni negativi indicano ribasso. Gli altri casi sono di transizione.</p>
<label>Selezione<br><select id="model"></select></label><label>Periodo<br><select id="period"><option>2026</option><option>2025</option><option>2024</option><option value="tutto">34 piani</option></select></label>
<div id="cards" aria-live="polite"></div><small>Le medie e le mediane delle coppie sono calcolate su finestre di 21 sedute, anche sovrapposte. Le perdite contano singole selezioni, anche ripetute.</small>
<p><label>Segnali delle singole azioni<br><select id="filter"><option value="all">Tutte</option><option value="bear">Almeno un ribasso</option><option value="none">Nessun ribasso</option><option value="bull">Tutti in rialzo</option></select></label></p>
<div id="result"></div><small>Il filtro modifica solo la tabella sottostante. ↑ Rialzo · ↓ Ribasso · ↔ Transizione. La colonna finale mostra il rendimento effettivo dopo 21 sedute.</small>
<div class="scroll"><table id="hist"><thead><tr><th>Piano</th><th>Titolo</th><th>Azione</th><th>Gruppo</th><th>SPY</th><th>Esito</th></tr></thead><tbody id="data"></tbody></table></div></article>
<article><h2>Rendimento medio per gruppo di testa</h2><p id="subtitle"></p>
<div class="scroll"><table><thead><tr><th>Stima</th><th>1</th><th>2</th><th>5</th><th>10</th><th>20</th><th>50</th></tr></thead><tbody id="ranks"></tbody></table></div>
<p><small>B è il nuovo modello di base. T aggiunge il titolo, C il gruppo e M il mercato. H aggiunge l’affidabilità storica. U94 è la graduatoria precedente e EQ02 la coppia finale precedente. Ogni modello usa tutte le azioni.</small></p></article>
<article><h2>Capire il risultato</h2>
<p>Nei 34 piani il 56,41% dei 100 titoli con maggiore probabilità di movimento secondo TCM si è mosso di almeno il 10% in valore assoluto. Con la sola volatilità passata la quota è 56,29%.</p>
<p>Nel 2026 il miglior piano TCM ha guadagnato il 69,81% in 21 sedute. Se lo si omette a posteriori, la media degli altri nove scende dal +3,28% del periodo completo al −4,12%. Questo controllo mostra quanto pesa il singolo episodio.</p>
<p>SPY era ribassista in soli 4 piani su 34. Le osservazioni sul mercato sono quindi poche. I 40 gruppi sono ricostruiti ogni mese con le ultime 126 sedute. Il rendimento del gruppo esclude il titolo osservato.</p></article>
<footer>Ricerca retrospettiva in USD · Universo IWV di dicembre 2026 ricostruito dopo il periodo di prova. Rendimenti lordi, senza stop o costi. Nessun rendimento di conto né segnale operativo.</footer>
<script>
const tables=__TABLES__,g=__G__,cal=__CAL__,by=id=>document.getElementById(id);
const titles={EQ02:"EQ02 · Coppie precedenti",B:"B · Modello base",T:"T · Titolo",C:"C · Gruppo",M:"M · Mercato",TC:"TC · Titolo e gruppo",TM:"TM · Titolo e mercato",CM:"CM · Gruppo e mercato",TCM:"TCM · Tre regimi",TCMH:"TCMH · Tre regimi e storico"};
by("model").innerHTML=Object.entries(titles).map(([v,t])=>'<option value="'+v+'">'+t+'</option>').join("");
const pct=x=>(x>0?"+":"")+(100*x).toFixed(2).replace(".",",")+"%";
const color=x=>'<span class="'+(x<0?"neg":"pos")+'">'+pct(x)+'</span>';
const state=x=>'<span class="'+["down","flat","up"][x+1]+'" title="'+["Ribasso","Transizione","Rialzo"][x+1]+'">'+["↓","↔","↑"][x+1]+'</span>';
function draw(){
 const m=by("model").value,y=by("period").value,f=by("filter").value,valid=d=>y==="tutto"||d.startsWith(y);
 const all=tables[m].filter(row=>valid(row[0])),a=all.filter(row=>{let v=Math.min(...row.slice(2,5));return f==="all"||(f==="bear"&&v<0)||(f==="none"&&v>=0)||(f==="bull"&&v===1)});
 const entries=g.filter(r=>r[2]===y),r=entries.find(r=>r[0]===m&&r[1]===2);
 by("cards").innerHTML=[["Media coppie",color(r[3])],["Mediana",color(r[4])],["Sopra il paniere",r[5]+" / "+r[6]],["Titoli in perdita",all.filter(v=>v[5]<0).length+" / "+all.length]].map(([k,v])=>'<div><small>'+k+'</small><b>'+v+'</b></div>').join("");
 by("result").textContent=a.length+' selezioni visibili, di cui '+a.filter(v=>v[5]<0).length+' in perdita.';
 by("data").innerHTML=a.map(([d,t,x,c,s,z])=>'<tr><td>'+d.slice(2).split("-").reverse().join("/")+'</td><td><b>'+t+'</b></td><td>'+state(x)+'</td><td>'+state(c)+'</td><td>'+state(s)+'</td><td>'+color(z)+'</td></tr>').join("");
 const u=cal.filter(r=>valid(r[0]));by("subtitle").textContent=(y==="tutto"?"Tutto il periodo":y)+" · Media dei mille titoli "+pct(u.reduce((s,v)=>s+v[2],0)/u.length);
 by("ranks").innerHTML=["EQ02","U94","B","T","C","M","TC","TM","CM","TCM","TCMH"].map(v=>'<tr'+(m===v?' style="background:#edf5f5"':'')+'><td><b>'+v+'</b></td>'+[1,2,5,10,20,50].map(k=>{let z=entries.find(r=>r[0]===v&&r[1]===k);return '<td>'+(z?color(z[3]):"–")+'</td>'}).join("")+'</tr>').join("");
}
document.querySelectorAll("select").forEach(x=>x.onchange=draw);draw();
</script></html>"""
for key,data in [('TABLES',tables),('G',table),('CAL',cal)]:
    page=page.replace('__'+key+'__',json.dumps(data,separators=(',',':'),allow_nan=False))
(out/'Perseo_EQ03.html').write_text(page,encoding='utf8')
