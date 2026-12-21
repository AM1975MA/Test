"""Rapporto autonomo per ET190. I filtri restano calcolati sui quattro scenari."""
from pathlib import Path
import pandas as pd,sys,json,subprocess,re
D=Path(__file__).resolve().parent
url='https://github.com/AM1975MA/Test/blob/7e4784b0765114f9d4f12dccff2c3537637c8670/research/perseo_20261124/et/et190/'
style="""*{box-sizing:border-box}body{margin:0;background:#f2f4f4;color:#163244;font:16px/1.53 system-ui,-apple-system,Arial,sans-serif;font-variant-numeric:tabular-nums}h1,h2,h3,p{margin:0 0 14px}h1,h2,h3{line-height:1.13;letter-spacing:-.03em}h1{font-size:clamp(34px,5vw,56px);max-width:880px}h2{font-size:clamp(23px,3vw,32px)}h3{font-size:21px;margin-top:24px}p{max-width:940px}a{color:#08665d;text-underline-offset:3px}header{background:#102e41;color:#fff;border-top:6px solid #31b79b}header>div,main,nav{max-width:1130px;margin:auto;padding:28px 25px}header>div{padding-top:40px;padding-bottom:38px}header p{font-size:18px;color:#d5e7ee}nav{display:flex;gap:22px;overflow:auto;white-space:nowrap;font-size:14px;padding-block:16px;font-weight:650}nav a{text-decoration:none}main{padding-top:0}section{border:1px solid #dce5e7;background:white;padding:28px 30px;border-radius:12px;margin-bottom:18px}.tag{font-weight:730;font-size:12px;letter-spacing:.11em;text-transform:uppercase;color:#0c7769;margin-bottom:11px}header .tag{color:#7fe4cf}small,.small{display:block;color:#506977;font-size:13px;font-weight:400;line-height:1.48}.cards,.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.cards>div{background:#204256;border-radius:9px;padding:14px 18px;font-size:14px;color:#dcebef}.cards b,.stats b{font-size:30px;line-height:1.3;letter-spacing:-.035em;display:block}.cards b{color:#fff}.stats>div{background:#edf5f4;padding:12px 16px;border-radius:9px}.stats b{color:#096858}strong{font-weight:700}.scroll,.chart{overflow:auto;margin:15px 0 12px}.scroll{border:1px solid #e1e9e9;border-radius:8px}table{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap}td,th{padding:10px 12px;text-align:right}th{background:#e8eef0;color:#365465;font-size:12px}td{border-top:1px solid #e7ebed}td:first-child,th:first-child{text-align:left;font-weight:620}tr.good{background:#e7f6ed}tr.warn{background:#fff3df}tr.light{background:#f1f5f7}.note{text-align:left;white-space:normal;min-width:255px;font-size:13px}td:first-child small{max-width:240px;white-space:normal}.hint{background:#edf5f4;padding:16px 19px;border-left:4px solid #128576;font-size:15px;margin-top:15px}.selector{display:grid;grid-template-columns:1fr 1.4fr;gap:15px;margin:17px 0}label{font-weight:650;font-size:14px}select{display:block;width:100%;background:#fff;color:#0d3545;border-radius:6px;border:1px solid #96b0ba;font:inherit;padding:12px 7px;margin-top:4px}svg{display:block;width:100%;min-width:620px}.legend{font-size:14px;font-weight:650;margin:15px 0 0}.legend b{color:#087b6b}.legend span{color:#627c94}.foot{color:#57727b;font-size:13px;margin:17px 0}details{margin-top:13px}summary{cursor:pointer;font-weight:680;color:#0c7163}
@media(max-width:680px){header>div,main,nav{padding:18px 12px}main{padding-top:0}section{padding:18px 14px}.cards,.selector{grid-template-columns:1fr;gap:9px}.cards>div{padding:13px}.cards b{font-size:23px;float:right;margin-left:10px}.stats{gap:5px}.stats>div{padding:8px 6px;font-size:12px}.stats b{font-size:19px}.stats small{font-size:11px}body{font-size:15px}th,td{font-size:13px;padding:9px}.note{min-width:205px}}
@media print{body{background:white}nav,.selector{display:none}.scroll,.chart{overflow:visible}section{border:0;padding:13px 0}table{font-size:10px}td,th{padding:6px;font-size:10px}td small,.note{font-size:10px}tr,h2,.cards{break-inside:avoid}h2,h3{break-after:avoid}}




nav{flex-wrap:wrap;gap:8px 18px}.selector{grid-template-columns:repeat(3,minmax(0,1fr))}select{width:100%;min-width:0}td:first-child,th:first-child{position:sticky;left:0;background:#f1f6f7}.scroll tr:hover td{background:#e8f4f3}#panel{border-top:5px solid #08786d}.stripe{display:grid;grid-template-columns:112px 1fr 78px;align-items:center;margin:10px 0;gap:8px;font-size:14px}.stripe b{text-align:right}.lane{background:#eef1f3;border-radius:4px;height:20px;position:relative}.lane:before{content:'';position:absolute;left:50%;height:100%;width:1px;background:#6c8390}.lane i{position:absolute;height:12px;top:4px;border-radius:2px}.fine{font-size:13px;color:#516676;margin-top:16px}
@media(max-width:700px){.selector{grid-template-columns:minmax(0,1fr);gap:10px}.stripe{grid-template-columns:94px 1fr 58px;font-size:13px}.cards>div{display:flex;align-items:center;justify-content:space-between;gap:8px}.cards b{float:none;margin:0;font-size:20px}header h1{font-size:31px}td:first-child,th:first-child{max-width:128px;white-space:normal}}
@media print{#panel{display:none}.scroll{overflow:visible}table,th,td{font-size:9px;white-space:normal}tr{break-inside:avoid}}"""
body=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',str(D/'README.md')],text=True)
body=re.sub(r'^<h1.*?</h1>\s*','',body)
body=re.sub(r'href="(?!https://)','href="'+url,body).replace('<table>','<div class="scroll" tabindex="0"><table>').replace('</table>','</table></div>').replace('<p><a href=', '<p class="foot"><a href=')
parts=re.split(r'<h2 id="[^"]+">',body);assert len(parts)==6
t=pd.read_csv(D/'out/conti.csv')
fields=['strategia','CAGR','DD','combinato','costoDoppio','ritardo','passa','n','rischio','vince']
data={f'{h}|{m}|{g}':q[fields].values.tolist() for (h,m,g),q in t.groupby(['mesi','area','gruppo'])}
assert len(data)==36
panel="""<section id="panel"><div class="tag">Confronto interattivo · Dati storici</div><h2>Chi supera UNICA?</h2>
<p>Il grafico mostra lo scarto di CAGR in punti percentuali. Nel catalogo completo si confronta un conto. Nei gruppi si confrontano le mediane.</p>
<div class="selector"><label>Mercato<select id="market"><option>TR</option><option>USA</option><option>EU</option></select></label>
<label>Paniere<select id="group"><option value="catalogo">Catalogo intero</option><option value="90">Tutti i 90 panieri</option><option>40%</option><option>60%</option><option>80%</option></select></label>
<label>Periodo<select id="period"><option value="34">34 mesi dal 2024</option><option value="58">58 mesi dal 2022</option></select></label>
<label>Scenario di rendimento<select id="scenario"><option value="1">Base</option><option value="4">Costi doppi</option><option value="5">Ritardo</option><option value="3">Combinato</option></select></label></div>
<div aria-live="polite"><div id="chart"></div><p id="caption" class="fine"></p><div id="results" class="scroll" tabindex="0"></div></div>
<p class="fine">Il calo massimo è quello dello scenario base. I filtri di ammissione considerano sempre tutti e quattro gli scenari. Lo scenario selezionato cambia solo il CAGR visualizzato e lo scarto indicato dal grafico.</p></section>"""
js="""const data="""+json.dumps(data,ensure_ascii=False,allow_nan=False)+""";
const el=x=>document.getElementById(x);
const fmt=(x,sign=false)=>new Intl.NumberFormat('it-IT',{minimumFractionDigits:2,maximumFractionDigits:2,signDisplay:sign?'exceptZero':'auto'}).format(100*x).replace('-','−');
function update(){
const m=el('market').value,g=el('group').value,p=el('period').value,k=+el('scenario').value;
const rows=data[p+'|'+m+'|'+g];const ref=rows[0][k],n=rows[0][7];
const max=Math.ceil(Math.max(...rows.map(r=>Math.abs(r[k]-ref)))*100)/100||.01;
let tab='<table><thead><tr><th>Strategia</th><th>CAGR</th><th>Calo base</th><th>Entro rischio</th><th>Tutti i filtri</th></tr></thead><tbody>';
el('chart').innerHTML=rows.map((r,i)=>{
const y=r[k]-ref,x=y/max*49;
tab+='<tr><td>'+r[0]+'</td><td>'+fmt(r[k])+'%</td><td>'+fmt(r[2])+'%</td><td>'+r[8]+'/'+n+'</td><td>'+(i?r[6]+'/'+n:'Riferimento')+'</td></tr>';
return i?'<div class="stripe"><span>'+r[0]+'</span><div class="lane"><i style="left:'+(50+Math.min(x,0))+'%;width:'+Math.abs(x)+'%;background:'+(x<0?'#b65330':'#087b6b')+'"></i></div><b>'+fmt(y,true)+'</b></div>':'';
}).join('');
el('caption').textContent='Zero al centro. Scala da −'+fmt(max)+' a +'+fmt(max)+' punti. CAGR di UNICA '+fmt(ref)+'%.';
el('results').innerHTML=tab+'</tbody></table>';
}
for(let id of ['market','group','period','scenario'])el(id).onchange=update;update();
"""
page="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo ET190 · Tre panieri</title><style>"""+style+"""</style></head>
<body><header><div><div class="tag">Perseo ETF &nbsp; / &nbsp; ET190 &nbsp; · &nbsp; 21 dicembre 2026</div>
<h1>Quale strategia regge sui tre panieri?</h1><p>Otto strategie su USA, Europa e Trade Republic. Dal 2 gennaio 2024 al 2 novembre 2026.</p>
<div class="cards"><div><b>3 su 3</b>Cataloghi superati da E0013</div><div><b>2 su 90</b>Terne superate da E0013</div><div><b>32 su 90</b>Panieri TR superati da O_7</div></div></div></header>
<nav><a href="#s1">Cataloghi</a><a href="#panel">Confronto interattivo</a><a href="#s2">Terne</a><a href="#s3">Pesi e avvisi</a><a href="#s4">Tre esempi TR</a><a href="#s5">Decisione</a></nav><main>"""
for i,part in enumerate(parts[1:],1):
 page+=f'<section id="s{i}"><h2>'+part.split('</h2>',1)[0]+'</h2>'+(parts[0] if i==1 else '')+part.split('</h2>',1)[1]+'</section>'
 if i==1:page+=panel
page+='<p class="fine">I dati del rapporto restano disponibili offline. I collegamenti alle prove richiedono accesso al repository Test.</p></main><script>'+js+'</script></body></html>'
Path(sys.argv[1] if len(sys.argv)>1 else D.parent/'Perseo_ET190.html').write_text(page)
