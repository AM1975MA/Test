"""Rapporto HTML offline. Estende il formato del rapporto ET184."""
from pathlib import Path
import numpy as np,pandas as pd,sys,json
root=Path(__file__).resolve().parents[1]
def read(n):
 f=root/'et185'/'out'/(n+'.csv')
 return pd.read_csv(f if f.exists() else str(f)+'.gz')
def pct(x):return f'{100*x:.2f}%'.replace('.',',')
def pp(x):return f'{x*100:+.2f}'.replace('.',',').replace('-','−')
def tab(cols,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in cols.split('|'))+'</tr></thead><tbody>'+''.join('<tr class="'+c+'">'+''.join('<td>'+str(s)+'</td>' for s in r)+'</tr>' for c,r in rows)+'</tbody></table></div>'
def shade(k):return 'good' if k=='DIN' else 'light' if k=='R3' else 'warn' if k=='S11' else ''
eco=read('economia').query("taglia in [0,100]").set_index(['fase','area','mesi','modello']).sort_index()
lim=read('limiti').set_index(['fase','area','mesi','ref','modello']).sort_index()
roll=read('finestre').query('primaria').set_index(['fase','area','mesi','modello']).sort_index()
stress=read('attriti').query('mesi==34').set_index(['fase','area','modello','scenario']).sort_index()
drop=read('mesi_esclusi').query("tipo=='top3'").set_index(['fase','area','modello']).sort_index()
cl=read('bande_conto').query("area=='TR' and blocco==6").set_index('contrasto')
pre=read('accuratezza').query("area=='TR' and fase=='verifica' and peso=='repliche'").set_index(['obiettivo','versione'])
models=['R3','DIN','DIRETTO','S11','R2','E14','UNICA','G1','G0','CH','CK','P','V','C0','FAV','R2dal24','E0414','E0414+C']
assert set(models)==set(eco.index.get_level_values(3))
groups={'TR':'TR · 90 panieri di verifica','catalogo':'TR · catalogo intero','tutti':'TR · tutti i 300 panieri','TUTTI':'Tre aree · 270 panieri','USA':'USA · 90 panieri','EU':'Europa · 90 panieri'}
displays={}
for v in groups:
 phase,area=(v,'TR') if v in ['catalogo','tutti'] else ('verifica',v)
 table={}
 for k in models:
  key=(phase,area,34,k);row=eco.loc[key]
  threes=drop.loc[(phase,area,k)]
  table[k]=dict(med=row.med,risk=row.dd90,ddMax=row.ddMax,delta=row.diffMed,win=int(row.batteR3),tot=int(row.n),
    riskOK=int(lim.loc[(phase,area,34,'UNICA',k),'tutti4']),entire=eco.loc[(phase,area,58,k),'med'],
    exc=threes.esclusi,exDelta=threes.diffMed,
    scenarios=[[stress.loc[(phase,area,k,sc),s] for s in ['med','diffMed','dd90']] for sc in ['base','cost','lag','joint']],
    win12=roll.loc[(phase,area,12,k)].sort_values('inizio').diffMed.tolist(),
    win24=roll.loc[(phase,area,24,k)].sort_values('inizio').diffMed.tolist())
 displays[v]=table
def opts(x):return ''.join('<option value="'+k+'">'+v+'</option>' for k,v in x.items())
rows=[];years=[];intervals=[]
for k in models[:7]:
 z=eco.loc['verifica','TR',34,k]
 rows.append((shade(k),[k,pct(z.med),pp(z.diffMed) if k!='R3' else '—',pct(z.p10),pct(z.dd90),str(int(z.batteR3))+'/90' if k!='R3' else '—',str(displays['TR'][k]['riskOK'])+'/90']))
 years.append((shade(k),[k]+[pct(eco.loc[f,'TR',n,k].med) for f,n in [('verifica',34),('verifica',58),('catalogo',34),('catalogo',58)]]))
 if k in ['DIN','DIRETTO','S11','R2']:
  q=cl.loc[k+'/R3'];h=displays['TR'][k]
  intervals.append((shade(k),[k,pp(q.delta),pp(q.lo95)+' … '+pp(q.hi95),pp(h['exDelta']),str(sum(t>1e-12 for t in h['win12']))+'/23',str(sum(t>1e-12 for t in h['win24']))+'/11']))
prows=[]
for k,name in [('costante','Costanti 0,5 e 0'),('origine','ET184'),('B','B · comune'),('T','T · per area'),('H','H · media B e T'),('K','K · ricalibrato')]:
 z=pre.loc['P',k];u=pre.loc['V',k]
 prows.append(('light' if k=='costante' else '',[name,f'{z.errore:.6f}'.replace('.',','),pct(z.accuratezza),f'{u.errore:.8f}'.replace('.',','),pct(u.accuratezza)]))
html='''<!doctype html><html lang="it"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ET185 · Trade Republic e pesi dinamici</title><style>
*{box-sizing:border-box}body{margin:0;background:#f2f4f4;color:#163244;font:16px/1.53 system-ui,-apple-system,Arial,sans-serif;font-variant-numeric:tabular-nums}h1,h2,h3,p{margin:0 0 14px}h1,h2,h3{line-height:1.13;letter-spacing:-.03em}h1{font-size:clamp(34px,5vw,56px);max-width:880px}h2{font-size:clamp(23px,3vw,32px)}h3{font-size:21px;margin-top:24px}p{max-width:940px}a{color:#08665d;text-underline-offset:3px}header{background:#102e41;color:#fff;border-top:6px solid #31b79b}header>div,main,nav{max-width:1130px;margin:auto;padding:28px 25px}header>div{padding-top:40px;padding-bottom:38px}header p{font-size:18px;color:#d5e7ee}nav{display:flex;gap:22px;overflow:auto;white-space:nowrap;font-size:14px;padding-block:16px;font-weight:650}nav a{text-decoration:none}main{padding-top:0}section{border:1px solid #dce5e7;background:white;padding:28px 30px;border-radius:12px;margin-bottom:18px}.tag{font-weight:730;font-size:12px;letter-spacing:.11em;text-transform:uppercase;color:#0c7769;margin-bottom:11px}header .tag{color:#7fe4cf}small,.small{display:block;color:#506977;font-size:13px;font-weight:400;line-height:1.48}.cards,.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.cards>div{background:#204256;border-radius:9px;padding:14px 18px;font-size:14px;color:#dcebef}.cards b,.stats b{font-size:30px;line-height:1.3;letter-spacing:-.035em;display:block}.cards b{color:#fff}.stats>div{background:#edf5f4;padding:12px 16px;border-radius:9px}.stats b{color:#096858}strong{font-weight:700}.scroll,.chart{overflow:auto;margin:15px 0 12px}.scroll{border:1px solid #e1e9e9;border-radius:8px}table{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap}td,th{padding:10px 12px;text-align:right}th{background:#e8eef0;color:#365465;font-size:12px}td{border-top:1px solid #e7ebed}td:first-child,th:first-child{text-align:left;font-weight:620}tr.good{background:#e7f6ed}tr.warn{background:#fff3df}tr.light{background:#f1f5f7}.note{text-align:left;white-space:normal;min-width:255px;font-size:13px}td:first-child small{max-width:240px;white-space:normal}.hint{background:#edf5f4;padding:16px 19px;border-left:4px solid #128576;font-size:15px;margin-top:15px}.selector{display:grid;grid-template-columns:1fr 1.4fr;gap:15px;margin:17px 0}label{font-weight:650;font-size:14px}select{display:block;width:100%;background:#fff;color:#0d3545;border-radius:6px;border:1px solid #96b0ba;font:inherit;padding:12px 7px;margin-top:4px}svg{display:block;width:100%;min-width:620px}.legend{font-size:14px;font-weight:650;margin:15px 0 0}.legend b{color:#087b6b}.legend span{color:#627c94}.foot{color:#57727b;font-size:13px;margin:17px 0}details{margin-top:13px}summary{cursor:pointer;font-weight:680;color:#0c7163}
@media(max-width:680px){header>div,main,nav{padding:18px 12px}main{padding-top:0}section{padding:18px 14px}.cards,.selector{grid-template-columns:1fr;gap:9px}.cards>div{padding:13px}.cards b{font-size:23px;float:right;margin-left:10px}.stats{gap:5px}.stats>div{padding:8px 6px;font-size:12px}.stats b{font-size:19px}.stats small{font-size:11px}body{font-size:15px}th,td{font-size:13px;padding:9px}.note{min-width:205px}}
@media print{body{background:white}nav,.selector{display:none}.scroll,.chart{overflow:visible}section{border:0;padding:13px 0}table{font-size:10px}td,th{padding:6px;font-size:10px}td small,.note{font-size:10px}tr,h2,.cards{break-inside:avoid}h2,h3{break-after:avoid}}

header p{max-width:855px}h1{max-width:920px}main{overflow-wrap:anywhere}select{max-width:100%}.selector{grid-template-columns:1.55fr 1fr 1fr}label{min-width:0}td:first-child,th:first-child{position:sticky;left:0;background:#f4f8f8}tr.good td:first-child{background:#d7efe5}tr.warn td:first-child{background:#ffead0}th:first-child{background:#e8eef0}figure{margin:18px 0 10px}figcaption{font-size:14px;color:#49626e}header .cards>div{line-height:1.4}header p{line-height:1.55}.stats>div{min-width:0}p.small{margin:4px 0 14px}#plot{min-width:0}#frase{margin-top:16px}nav{flex-wrap:wrap;gap:8px 18px;font-size:14px}nav a:hover{text-decoration:underline}details p{margin:12px 0}#chio{font-size:14px} @media(max-width:680px){.selector{grid-template-columns:1fr 1fr}.selector label:first-child{grid-column:span 2}.stats b{font-size:clamp(16px,4.7vw,21px)}header .cards>div{display:flex;align-items:center;gap:12px}.cards b{min-width:91px;float:none;margin:0;font-size:22px}header p{font-size:16px}.cards>div{font-size:13px}nav{font-size:13px;gap:6px 12px}.stats>div{display:flex;flex-direction:column;justify-content:space-between}td,th{padding:9px 10px}td{font-size:13px}} @media print{section{break-inside:avoid}header{color:#102e41;background:white}header p,header .tag,header .cards div,header .cards b{color:#102e41;background:white}section{margin-bottom:6px}header>div{padding-block:15px}#plot{max-height:230px}}
</style></head><body>
<header><div><div class="tag">Perseo &nbsp; / &nbsp; ET185 &nbsp; · &nbsp; 21 dicembre 2026</div>
<h1>Su Trade Republic, DIN supera il 50/50 in 81 panieri su 90</h1>
<p>Dal 2 gennaio 2024 al 2 novembre 2026, il CAGR mediano sale dal 50,87% di R3 al 52,29% di DIN. Il margine supera la soglia di un punto. I 34 mesi comuni lasciano però aperta la possibilità che il vantaggio dipenda dal periodo.</p>
<div class="cards"><div><b>+1,43 pp</b>Vantaggio di DIN su R3 nei 90 panieri TR di verifica</div><div><b>58 su 90</b>Panieri DIN entro il limite di rischio rispetto a UNICA in tutti gli scenari</div><div><b>+0,74 pp</b>Vantaggio residuo di DIN togliendo i tre mesi più favorevoli</div></div></div></header>
<nav><a href="#riscontro">Risultati</a><a href="#stabilita">Stabilità</a><a href="#confronta">Confronto interattivo</a><a href="#segnali">Previsioni</a><a href="#catalogo">Catalogo TR</a><a href="#metodo">Metodo</a></nav>
<main><section id="riscontro"><div class="tag">01 &nbsp; / &nbsp; 90 panieri TR · 34 mesi</div><h2>DIN e DIRETTO cambiano la scelta del peso</h2>
<p>R3 assegna il 50% a ciascuno dei due ETF prima delle protezioni. DIN aumenta il peso di un ETF quando i segnali concordano e il guadagno previsto supera una soglia di incertezza. DIRETTO sceglie in base al solo guadagno previsto. S11 è il confronto storico più concentrato.</p>
'''+tab('Regola|CAGR mediano|Δ R3 · pp|CAGR P10|Perdita P90|Batte R3|Entro limite',rows)+'''
<p class="small">P10 descrive la coda bassa del rendimento. P90 è il 90° percentile delle perdite massime alle aperture. Il limite richiede che, su ciascun conto, la perdita non superi quella di UNICA di oltre un punto percentuale in nessuno dei quattro scenari. Su schermi piccoli le tabelle scorrono lateralmente.</p>
<p><strong>DIRETTO ha 0,15 punti di vantaggio tra le mediane, ma perde contro DIN in 50 casi su 90.</strong> Confrontando i due modelli sullo stesso paniere, la mediana delle differenze è di 0,16 punti a favore di DIN. Rispettano il limite rispetto a R3 rispettivamente 66 e 80 conti.</p>
<p class="hint"><strong>Decisione di ricerca.</strong> Tenere DIN come confronto per le prossime date. UNICA resta il riferimento ed E14 la candidata precedente. Nessuna modifica operativa.</p></section>
<section id="stabilita"><div class="tag">02 &nbsp; / &nbsp; Sensibilità al periodo</div><h2>Il vantaggio di S11 dipende da pochi mesi</h2>
<p>Per S11 i mesi di aprile, febbraio e giugno 2026 contribuiscono di più allo scarto medio logaritmico rispetto a R3. Escludendoli, il margine passa da +4,97 a −2,67 punti. Per DIN i mesi più favorevoli sono settembre e giugno 2024 e aprile 2025.</p>
'''+tab('Regola|Δ R3 · pp|Banda 95% · pp|Senza i 3 mesi · pp|Finestre 12 mesi vinte|24 mesi vinte',intervals)+'''
<p class="small">Ogni modello perde i propri tre mesi migliori nel confronto con R3. I pesi già decisi restano fermi. Le finestre sovrapposte condividono gran parte dei dati. Le bande al 95% correggono insieme 54 confronti su TR e sui 270 panieri, con blocchi di sei mesi. Due confronti coincidono esattamente su TR. Tutti gli altri includono zero anche con blocchi di tre e dodici mesi.</p></section>
<section id="confronta"><div class="tag">03 &nbsp; / &nbsp; Esplora le 18 regole</div><h2>Quanto cambia il risultato spostando la data iniziale?</h2>
<p class="small">Le selezioni cambiano solo questa sezione. Il grafico mostra lo scarto di rendimento annualizzato rispetto a R3 in punti percentuali, per mese di inizio della finestra.</p>
<div class="selector"><label>Campione<select id="market">'''+opts(groups)+'''</select></label><label>Regola<select id="rule">'''+opts({k:k for k in models if k!='R3'})+'''</select></label><label>Finestra<select id="horizon"><option value="12">12 mesi</option><option value="24">24 mesi</option></select></label></div>
<div class="stats" id="stats" aria-live="polite"></div><figure><svg id="plot" role="img"></svg><figcaption id="caption"></figcaption></figure><div id="frase"></div><div id="costs"></div><p class="small" id="chio"></p><noscript>Aprire il rapporto con JavaScript attivo per esplorare i campioni. Le tabelle fisse riportano i risultati principali.</noscript>
</section>
<section id="segnali"><div class="tag">04 &nbsp; / &nbsp; 3.791 osservazioni TR appaiate</div><h2>La probabilità ricalibrata indica sempre lo stesso lato</h2>
<p>P stima la probabilità che il secondo ETF batta il primo. V stima il beneficio netto dello scambio dei pesi di E14. Su TR la probabilità ricalibrata K varia dal 52,28% al 55,81% e favorisce sempre il secondo ETF. La pendenza della calibrazione è zero in 11 trimestri su 12.</p>
'''+tab('Previsione|Brier di P|Segno P|Errore quadratico V|Segno V',prows)+'''
<p class="small">Per entrambi gli errori è preferibile il valore minore. Le previsioni neutrali valgono mezza risposta corretta. I 3.791 confronti comprendono 718 coppie distinte per data. Ai 34 mesi si assegna lo stesso peso. K migliora gli errori rispetto a ET184, ma resta peggiore delle due costanti. Nessuno dei 44 test previsionali supera la correzione a sei mesi.</p>
<h3>Che cosa fanno i diversi filtri</h3>
<p>La concordanza dei segnali K suggerisce un sovrappeso in 2.329 occasioni su 3.870. Chiedere un guadagno stimato positivo lo riduce a 2.082. Richiedere anche il superamento di un errore standard lascia 803 occasioni su 28 date. Il CAGR mediano passa dal 51,39% al 51,28% e infine al 52,29%.</p>
<p>DIN porta sempre il secondo ETF a due terzi in queste 803 occasioni. Il 75% non scatta mai e i risultati coincidono con G1. DIRETTO aggiunge 322 sovrappesi sul primo ETF. Il vantaggio economico della selezione resta da confermare su periodi nuovi.</p>
<details><summary>Come leggere le sigle delle altre regole</summary><p>R2 usa i pesi F7 e la concordanza storica, R2dal24 inizia dal 2024. E14, E0414 ed E0414+C sono confronti precedenti. P e V usano un solo segnale. C0, CH e CK richiedono concordanza nelle versioni originale, combinata e ricalibrata. G0 aggiunge il guadagno positivo. G1 richiede un errore standard di margine. FAV consente a DIN di aumentare soltanto la quota del primo ETF. Le protezioni intervengono dopo la scelta del peso.</p></details></section>
<section id="catalogo"><div class="tag">05 &nbsp; / &nbsp; Due popolazioni diverse</div><h2>Il catalogo TR intero cambia la graduatoria</h2>
<p>Il catalogo completo genera un singolo conto per regola. E14 supera DIN e DIRETTO in entrambi i periodi e rispetta il limite nei quattro scenari. S11 ottiene il CAGR più alto tra i modelli in tabella, ma supera il limite. Sui 90 panieri il profilo di rischio di S11 peggiora ulteriormente.</p>
'''+tab('Regola|90 TR · 34 mesi|90 TR · 58 mesi|Catalogo · 34 mesi|Catalogo · 58 mesi',years)+'''
<p class="small">CAGR al netto dei costi simulati, prima delle imposte. I 58 mesi iniziano il 3 gennaio 2022. Fino alla prima decisione del 2024 le regole nuove seguono R3. Le mediane dei 90 panieri e il rendimento di un unico conto rispondono a domande diverse.</p></section>
<section id="metodo"><div class="tag">06 &nbsp; / &nbsp; Verifica e replica</div><h2>Quale evidenza manca ancora</h2>
<p>La selezione ha usato 630 panieri. I 270 di verifica condividono gli stessi mesi e parte dei titoli. USA ed Europa servono da controlli statistici. Sui 90 panieri statunitensi DIN aggiunge 0,82 punti rispetto a R3, sui 90 europei ne perde 0,95. La strategia futura riguarda solo Trade Republic.</p>
<p>I test ricampionano simultaneamente i mesi di tutti i conti 4.000 volte per ogni lunghezza di blocco. Le bande condizionate ai percorsi non compensano l’intera ricerca passata. Occorrono date nuove, disponibilità storica verificata e costi effettivi. Le perdite sono misurate alle aperture e possono sottostimare i ribassi durante la giornata.</p>
<p class="foot"><a href="https://github.com/AM1975MA/Test/blob/ea797a17d2a05a9bbbbab9e038196bdbe9eac37e/research/perseo_20261124/et/et185/PIANO.md">Piano</a> · <a href="https://github.com/AM1975MA/Test/blob/ea797a17d2a05a9bbbbab9e038196bdbe9eac37e/research/perseo_20261124/et/et185/out/scelte.json">Scelte</a> · <a href="https://github.com/AM1975MA/Test/blob/ea797a17d2a05a9bbbbab9e038196bdbe9eac37e/research/perseo_20261124/et/et185/out/appaiati.csv">Confronti appaiati</a> · <a href="https://github.com/AM1975MA/Test/blob/ea797a17d2a05a9bbbbab9e038196bdbe9eac37e/research/perseo_20261124/et/et185/out/bande_conto.csv">Intervalli</a> · <a href="https://github.com/AM1975MA/Test/blob/ea797a17d2a05a9bbbbab9e038196bdbe9eac37e/research/perseo_20261124/et/et185/out/parita_ET184.csv">Replica dei riferimenti</a> · <a href="https://chatgpt.com/space/page_6b1e61953e948191969383f7fd01e41d">Wiki Perseo</a></p></section>
</main><script>
const data='''+json.dumps(displays,ensure_ascii=False,allow_nan=False,separators=(',',':'))+''';
const el=id=>document.getElementById(id);
const fmt=x=>(x*100).toLocaleString('it-IT',{minimumFractionDigits:2,maximumFractionDigits:2}).replace('-','−');
const pct=x=>fmt(x)+'%',pp=x=>(x>0?'+':'')+fmt(x);
function render(){
 const name=el('rule').value,market=el('market').value,h=el('horizon').value;
 const record=data[market][name],a=record['win'+h],n=a.length;
 el('stats').innerHTML=[['CAGR · 34 mesi',pct(record.med)],['Δ R3 · pp',pp(record.delta)],['Finestre vinte',a.filter(v=>v>1e-12).length+' / '+n]].map(r=>'<div><small>'+r[0]+'</small><b>'+r[1]+'</b></div>').join('');
 const svg=el('plot'),W=Math.max(266,Math.floor(svg.getBoundingClientRect().width)),H=W<480?214:239;
 const x=48,plot=W-x-6,space=plot/n,bw=Math.max(3,space*.7),lo=Math.min(...a,0),hi=Math.max(...a,0),range=hi-lo||.01;
 const ys=v=>18+(hi-v)/range*(H-54);
 let pic='';
 const ticks=[lo,hi,0];if(hi>0&&hi>range*.63)ticks.push(hi*.5);if(lo<0&&-lo>range*.63)ticks.push(lo*.5);
 const ok=[];
 for(const t of [0,...ticks]){
  if(ok.some(y=>Math.abs(y-ys(t))<17))continue;
  ok.push(ys(t));const y=ys(t);
  pic+='<line x1="'+x+'" x2="'+(W-5)+'" y1="'+y+'" y2="'+y+'" stroke="'+(t===0?'#496779':'#e2e8eb')+'"/><text x="'+(x-5)+'" y="'+(y+4)+'" text-anchor="end">'+(t*100).toFixed(1).replace('.',',')+'</text>';
 }
 const date=i=>String(i%12+1).padStart(2,'0')+'/'+(24+Math.floor(i/12));
 a.forEach((v,i)=>{
  const left=x+space*(i+.5),top=Math.min(ys(v),ys(0)),height=Math.abs(ys(v)-ys(0));
  pic+='<rect x="'+(left-bw/2)+'" y="'+top+'" width="'+bw+'" height="'+height+'" fill="'+(v>=0?'#087868':'#c9612e')+'"><title>'+date(i)+' · '+pp(v)+' punti</title></rect>';
  if(i%Math.ceil(n/(W<480?4:8))===0 && (W-x)-(left-x)>12)pic+='<text x="'+left+'" y="'+(H-12)+'" text-anchor="middle">'+date(i)+'</text>';
 });
 svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.setAttribute('aria-label',name+' contro R3, scarto in punti da '+pp(lo)+' a '+pp(hi));svg.innerHTML='<g font-size="11" fill="#46606e">'+pic+'</g>';
 el('caption').textContent=name+' rispetto a R3 · '+h+' mesi per finestra. Scarto minimo '+pp(Math.min(...a))+' e massimo '+pp(Math.max(...a))+' punti. In verde i vantaggi, in arancio gli svantaggi.';
 const sample=record.tot===1?'Il conto sul catalogo completo '+(record.riskOK?'rispetta':'supera')+' il limite di rischio.':record.win+' su '+record.tot+' conti battono R3 e '+record.riskOK+' rispettano il limite rispetto a UNICA.';
 el('frase').textContent=sample+' Sui 58 mesi il CAGR è '+pct(record.entire)+'. Nei 34 mesi, escludendo '+record.exc.replaceAll(',',', ')+', il margine su R3 diventa '+pp(record.exDelta)+' punti.';
 const th=record.tot===1?'Perdita massima':'Perdita P90';
 el('costs').innerHTML='<div class="scroll"><table><thead><tr><th>Scenario · 34 mesi</th><th>CAGR</th><th>Δ R3 · pp</th><th>'+th+'</th></tr></thead><tbody>'+record.scenarios.map((v,i)=>'<tr><td>'+['Base','Costi doppi','Ritardo','Combinato'][i]+'</td><td>'+pct(v[0])+'</td><td>'+pp(v[1])+'</td><td>'+pct(v[2])+'</td></tr>').join('')+'</tbody></table></div>';
 el('chio').textContent='Il costo base è 0,15% per lato più una unità monetaria per ordine. Raddoppia solo la parte percentuale. Il ritardo sposta le operazioni di una seduta. Lo stress combinato aggiunge 0,10% sugli stop oltre a costi doppi e ritardo.';
}
document.querySelectorAll('select').forEach(t=>t.addEventListener('change',render));window.addEventListener('resize',render);render();
</script></body></html>'''
target=Path(sys.argv[1]) if len(sys.argv)>1 else root/'Perseo_ET185.html'
target.write_text(html,encoding='utf-8')
