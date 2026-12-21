"""Rapporto offline ET189. Richiede Pandoc, dati aggregati e le etichette dell'archivio privato."""
from pathlib import Path
import pandas as pd,numpy as np,re,subprocess,sys,json,html
D=Path(__file__).resolve().parent
url='https://github.com/AM1975MA/Test/blob/b401db62dbf96fb421ba0b23f65c039f134d47c3/research/perseo_20261124/et/et189/'
out=D/'out'
style="""*{box-sizing:border-box}body{margin:0;background:#f2f4f4;color:#163244;font:16px/1.53 system-ui,-apple-system,Arial,sans-serif;font-variant-numeric:tabular-nums}h1,h2,h3,p{margin:0 0 14px}h1,h2,h3{line-height:1.13;letter-spacing:-.03em}h1{font-size:clamp(34px,5vw,56px);max-width:880px}h2{font-size:clamp(23px,3vw,32px)}h3{font-size:21px;margin-top:24px}p{max-width:940px}a{color:#08665d;text-underline-offset:3px}header{background:#102e41;color:#fff;border-top:6px solid #31b79b}header>div,main,nav{max-width:1130px;margin:auto;padding:28px 25px}header>div{padding-top:40px;padding-bottom:38px}header p{font-size:18px;color:#d5e7ee}nav{display:flex;gap:22px;overflow:auto;white-space:nowrap;font-size:14px;padding-block:16px;font-weight:650}nav a{text-decoration:none}main{padding-top:0}section{border:1px solid #dce5e7;background:white;padding:28px 30px;border-radius:12px;margin-bottom:18px}.tag{font-weight:730;font-size:12px;letter-spacing:.11em;text-transform:uppercase;color:#0c7769;margin-bottom:11px}header .tag{color:#7fe4cf}small,.small{display:block;color:#506977;font-size:13px;font-weight:400;line-height:1.48}.cards,.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.cards>div{background:#204256;border-radius:9px;padding:14px 18px;font-size:14px;color:#dcebef}.cards b,.stats b{font-size:30px;line-height:1.3;letter-spacing:-.035em;display:block}.cards b{color:#fff}.stats>div{background:#edf5f4;padding:12px 16px;border-radius:9px}.stats b{color:#096858}strong{font-weight:700}.scroll,.chart{overflow:auto;margin:15px 0 12px}.scroll{border:1px solid #e1e9e9;border-radius:8px}table{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap}td,th{padding:10px 12px;text-align:right}th{background:#e8eef0;color:#365465;font-size:12px}td{border-top:1px solid #e7ebed}td:first-child,th:first-child{text-align:left;font-weight:620}tr.good{background:#e7f6ed}tr.warn{background:#fff3df}tr.light{background:#f1f5f7}.note{text-align:left;white-space:normal;min-width:255px;font-size:13px}td:first-child small{max-width:240px;white-space:normal}.hint{background:#edf5f4;padding:16px 19px;border-left:4px solid #128576;font-size:15px;margin-top:15px}.selector{display:grid;grid-template-columns:1fr 1.4fr;gap:15px;margin:17px 0}label{font-weight:650;font-size:14px}select{display:block;width:100%;background:#fff;color:#0d3545;border-radius:6px;border:1px solid #96b0ba;font:inherit;padding:12px 7px;margin-top:4px}svg{display:block;width:100%;min-width:620px}.legend{font-size:14px;font-weight:650;margin:15px 0 0}.legend b{color:#087b6b}.legend span{color:#627c94}.foot{color:#57727b;font-size:13px;margin:17px 0}details{margin-top:13px}summary{cursor:pointer;font-weight:680;color:#0c7163}
@media(max-width:680px){header>div,main,nav{padding:18px 12px}main{padding-top:0}section{padding:18px 14px}.cards,.selector{grid-template-columns:1fr;gap:9px}.cards>div{padding:13px}.cards b{font-size:23px;float:right;margin-left:10px}.stats{gap:5px}.stats>div{padding:8px 6px;font-size:12px}.stats b{font-size:19px}.stats small{font-size:11px}body{font-size:15px}th,td{font-size:13px;padding:9px}.note{min-width:205px}}
@media print{body{background:white}nav,.selector{display:none}.scroll,.chart{overflow:visible}section{border:0;padding:13px 0}table{font-size:10px}td,th{padding:6px;font-size:10px}td small,.note{font-size:10px}tr,h2,.cards{break-inside:avoid}h2,h3{break-after:avoid}}


.barrow{display:grid;grid-template-columns:175px 1fr 80px;gap:12px;align-items:center;font-size:15px;margin-top:8px}.track{background:#edf1f3;border-radius:4px;position:relative;height:21px}.track:before{content:'';position:absolute;left:50%;height:100%;width:1px;background:#486479;z-index:2}.bar{position:absolute;height:13px;top:4px;border-radius:2px}.barrow b{text-align:right}#scale{font-size:13px;color:#516676;margin:14px 0}.scroll{border-right:2px solid #9bb9ba}.scroll th:first-child,.scroll td:first-child{position:sticky;left:0;background:#f2f7f7}.scroll tr:hover td{background:#edf5f4}.track em{position:absolute;left:50%}section h2{scroll-margin:20px}.tag{letter-spacing:.07em}nav{flex-wrap:wrap;gap:8px 18px}.fine{margin-top:20px;color:#496374;font-size:13px}#panel{border-top:5px solid #147f73}
@media(max-width:680px){.barrow{grid-template-columns:96px 1fr 58px;gap:6px;font-size:13px}.barrow b{font-size:13px}header h1{font-size:32px}.cards>div{display:flex;justify-content:space-between;align-items:center;gap:10px}.cards b{float:none;margin:0;font-size:20px}.cards{gap:7px}.scroll th:first-child,.scroll td:first-child{max-width:122px;white-space:normal}nav{font-size:13px}.selector{grid-template-columns:minmax(0,1fr)}}
@media print{#panel{display:none}.scroll{overflow:visible}table,th,td{font-size:9px;white-space:normal}tr{break-inside:avoid}header>div{padding-block:16px}}"""
body=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',str(D/'README.md')],text=True)
body=re.sub(r'^<h1.*?</h1>\s*','',body)
body=body.replace('href="','href="'+url).replace('<table>','<div class="scroll" tabindex="0"><table>').replace('</table>','</table></div>').replace('<p><a href=', '<p class="foot"><a href=')
parts=re.split(r'<h2 id="[^"]+">',body);assert len(parts)==6
t=pd.read_csv(out/'temi_TR.csv');s=pd.read_csv(out/'sensibilita_TR.csv')
data={}
for (g,sc,b,c),rows in t.groupby(['gruppo','scenario','strategia','riferimento']):
 v=s[(s.gruppo==g)&(s.scenario==sc)&(s.strategia==b)&(s.riferimento==c)].iloc[0]
 data['|'.join([g,sc,b,c])]=[[v.delta,v.cagr,v.baseRef,int(v.vince)]]+[[x.delta,x.cagr,x.cagrRif,int(x.vince)] for x in rows.itertuples()]
 assert list(rows.esclusi)==['oro','rame','Corea','oro_rame','oro_rame_Corea']
assert len(data)==25
arc=np.load(D.parent/'tmp189/percorsi_TR.npz');theme=np.load(D.parent/'tmp189/temi_TR.npz')
symbols=set(np.where(theme['ids'][-1])[0])|{1125,101}
ident=''.join('<tr><td>T%04d</td><td>%s</td><td style="text-align:left">%s</td></tr>'%(i,html.escape(arc['tickers'][i]),html.escape(arc['descr'][i].split('|')[0])) for i in sorted(symbols))
panel="""<section id="panel"><div class="tag">Simulazione storica · Controllo esplorativo</div>
<h2>Quanto resta del vantaggio?</h2>
<p>Il grafico mostra lo scarto di CAGR in punti percentuali. Ogni riga riparte dalla strategia originale e lascia in liquidità i pesi del gruppo indicato in entrambi i modelli.</p>
<div class="selector">
<label>Confronto<select id="duo"><option value="E0013|UNICA">E0013 su UNICA</option><option value="UNICA+O_7|UNICA">UNICA + O_7 su UNICA</option><option value="E0013|E14">E0013 su E14</option><option value="E14|UNICA">E14 su UNICA</option><option value="DIN|UNICA">DIN su UNICA</option></select></label>
<label>Conti e costi<select id="group"><option value="panieri|base">90 panieri · Base</option><option value="catalogo|base">Catalogo · Base</option><option value="catalogo|cost">Catalogo · Costo doppio</option><option value="catalogo|lag">Catalogo · Ritardo</option><option value="catalogo|joint">Catalogo · Stress combinato</option></select></label></div>
<div aria-live="polite"><div id="chart"></div><div id="scale"></div><div id="note" class="hint"></div></div>
<details><summary>Confronta anche i rendimenti assoluti</summary><div id="values" class="scroll" tabindex="0"></div></details>
<details><summary>Identificativi dei fondi esaminati su TR</summary><p class="fine">Etichette storiche normalizzate dal progetto. I primi tre gruppi includono sette indici di produttori auriferi, tre di produttori di rame e quattro sulla Corea. Gli indici su idrogeno e semiconduttori sono riferimenti aggiuntivi.</p><div class="scroll" tabindex="0"><table><thead><tr><th>Codice</th><th>ISIN</th><th style="text-align:left">Indice storico</th></tr></thead><tbody>"""+ident+"""</tbody></table></div></details></section>"""
js="""const data="""+json.dumps(data,ensure_ascii=False,allow_nan=False)+""";
const el=x=>document.getElementById(x);
const fmt=(x,sign=false)=>new Intl.NumberFormat('it-IT',{minimumFractionDigits:2,maximumFractionDigits:2,signDisplay:sign?'exceptZero':'auto'}).format(100*x).replace('-','−');
const keys=['Nessuna esclusione','Produttori d’oro','Produttori di rame','Corea','Oro e rame','Tutti e tre'];
function update(){
const gr=el('group').value,pair=el('duo').value,[model,ref]=pair.split('|'),basket=gr.startsWith('panieri');
const d=data[gr+'|'+pair],max=Math.ceil(Math.max(...d.map(x=>Math.abs(x[0])))*100)/100||.01;
let tab='<table><thead><tr><th>Esclusione</th><th>'+model+'</th><th>'+ref+'</th><th>Scarto in punti</th>'+(basket?'<th>Vittorie</th>':'')+'</tr></thead><tbody>';
el('chart').innerHTML=d.map(([y,r,u,n],i)=>{
const x=y/max*49;
tab+='<tr><td>'+keys[i]+'</td><td>'+fmt(r)+'%</td><td>'+fmt(u)+'%</td><td>'+fmt(y,true)+'</td>'+(basket?'<td>'+n+'/90</td>':'')+'</tr>';
return '<div class="barrow"><span>'+keys[i]+'</span><div class="track"><div class="bar" style="left:'+(50+Math.min(x,0))+'%;width:'+Math.abs(x)+'%;background:'+(x<0?'#b65330':'#087b6b')+'"></div></div><b>'+fmt(y,true)+'</b></div>'
}).join('');
el('scale').textContent='Zero al centro. Scala da −'+fmt(max)+' a +'+fmt(max)+' punti. '+(basket?'Differenza fra le mediane dei 90 panieri.':'Un solo conto sul catalogo completo.');
el('values').innerHTML=tab+'</tbody></table>';
const row=d[5];el('note').textContent='Escludendo i tre temi, '+model+' registra il '+fmt(row[1])+'% contro il '+fmt(row[2])+'% di '+ref+'. '+(basket?'Supera il riferimento in '+row[3]+' panieri su 90.':'Lo scarto di partenza era di '+fmt(d[0][0],true)+' punti.');
}
for(let id of ['duo','group'])el(id).onchange=update;update();
"""
page="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo ET189 · Decisione TR</title><style>"""+style+"""</style></head>
<body><header><div><div class="tag">Perseo ETF &nbsp; / &nbsp; ET189 &nbsp; · &nbsp; 21 dicembre 2026</div>
<h1>Trade Republic. Quale strategia passa alla prossima prova?</h1>
<p>Stesse sei strategie, 90 panieri e catalogo completo di TR. Dati dal 2 gennaio 2024 al 2 novembre 2026.</p>
<div class="cards"><div><b>UNICA</b>Riferimento invariato</div><div><b>O_7</b>Solo avvisi in simulazione</div><div><b>E0013</b>Confronto con E14</div></div></div></header>
<nav><a href="#s1">Decisione</a><a href="#panel">Prova le esclusioni</a><a href="#s2">Temi</a><a href="#s3">Decisioni chiave</a><a href="#s4">Perdite</a><a href="#s5">Prossima fase</a></nav><main>"""
for i,part in enumerate(parts[1:],1):
 page+=f'<section id="s{i}"><h2>'+part.split('</h2>',1)[0]+'</h2>'+(parts[0] if i==1 else '')+part.split('</h2>',1)[1]+'</section>'
 if i==1:page+=panel
page+='<p class="fine">Studio storico del progetto Perseo. Le tabelle e il simulatore sono disponibili offline. I collegamenti alle prove richiedono accesso al repository Test.</p></main><script>'+js+'</script></body></html>'
Path(sys.argv[1] if len(sys.argv)>1 else D.parent/'Perseo_ET189.html').write_text(page)
