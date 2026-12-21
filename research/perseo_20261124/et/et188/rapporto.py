"""Rapporto HTML offline. Numeri presi dai CSV aggregati verificati."""
from pathlib import Path
import pandas as pd,numpy as np,re,subprocess,sys,json
D=Path(__file__).resolve().parent
url='https://github.com/AM1975MA/Test/blob/cd17599eac7a9abde15776b5bca3a29b555cc7a9/research/perseo_20261124/et/et188/'
main=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',str(D/'README.md')],text=True)
main=re.sub(r'^<h1.*?</h1>\s*','',main)
main=main.replace('href="','href="'+url).replace('<table>','<div class="scroll" tabindex="0"><table>').replace('</table>','</table></div>')
main=main.replace('<p><a href=', '<p class="foot"><a href=')
parts=re.split(r'<h2 id="[^"]+">',main);assert len(parts)==6
style="""*{box-sizing:border-box}body{margin:0;background:#f2f4f4;color:#163244;font:16px/1.53 system-ui,-apple-system,Arial,sans-serif;font-variant-numeric:tabular-nums}h1,h2,h3,p{margin:0 0 14px}h1,h2,h3{line-height:1.13;letter-spacing:-.03em}h1{font-size:clamp(34px,5vw,56px);max-width:880px}h2{font-size:clamp(23px,3vw,32px)}h3{font-size:21px;margin-top:24px}p{max-width:940px}a{color:#08665d;text-underline-offset:3px}header{background:#102e41;color:#fff;border-top:6px solid #31b79b}header>div,main,nav{max-width:1130px;margin:auto;padding:28px 25px}header>div{padding-top:40px;padding-bottom:38px}header p{font-size:18px;color:#d5e7ee}nav{display:flex;gap:22px;overflow:auto;white-space:nowrap;font-size:14px;padding-block:16px;font-weight:650}nav a{text-decoration:none}main{padding-top:0}section{border:1px solid #dce5e7;background:white;padding:28px 30px;border-radius:12px;margin-bottom:18px}.tag{font-weight:730;font-size:12px;letter-spacing:.11em;text-transform:uppercase;color:#0c7769;margin-bottom:11px}header .tag{color:#7fe4cf}small,.small{display:block;color:#506977;font-size:13px;font-weight:400;line-height:1.48}.cards,.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.cards>div{background:#204256;border-radius:9px;padding:14px 18px;font-size:14px;color:#dcebef}.cards b,.stats b{font-size:30px;line-height:1.3;letter-spacing:-.035em;display:block}.cards b{color:#fff}.stats>div{background:#edf5f4;padding:12px 16px;border-radius:9px}.stats b{color:#096858}strong{font-weight:700}.scroll,.chart{overflow:auto;margin:15px 0 12px}.scroll{border:1px solid #e1e9e9;border-radius:8px}table{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap}td,th{padding:10px 12px;text-align:right}th{background:#e8eef0;color:#365465;font-size:12px}td{border-top:1px solid #e7ebed}td:first-child,th:first-child{text-align:left;font-weight:620}tr.good{background:#e7f6ed}tr.warn{background:#fff3df}tr.light{background:#f1f5f7}.note{text-align:left;white-space:normal;min-width:255px;font-size:13px}td:first-child small{max-width:240px;white-space:normal}.hint{background:#edf5f4;padding:16px 19px;border-left:4px solid #128576;font-size:15px;margin-top:15px}.selector{display:grid;grid-template-columns:1fr 1.4fr;gap:15px;margin:17px 0}label{font-weight:650;font-size:14px}select{display:block;width:100%;background:#fff;color:#0d3545;border-radius:6px;border:1px solid #96b0ba;font:inherit;padding:12px 7px;margin-top:4px}svg{display:block;width:100%;min-width:620px}.legend{font-size:14px;font-weight:650;margin:15px 0 0}.legend b{color:#087b6b}.legend span{color:#627c94}.foot{color:#57727b;font-size:13px;margin:17px 0}details{margin-top:13px}summary{cursor:pointer;font-weight:680;color:#0c7163}
@media(max-width:680px){header>div,main,nav{padding:18px 12px}main{padding-top:0}section{padding:18px 14px}.cards,.selector{grid-template-columns:1fr;gap:9px}.cards>div{padding:13px}.cards b{font-size:23px;float:right;margin-left:10px}.stats{gap:5px}.stats>div{padding:8px 6px;font-size:12px}.stats b{font-size:19px}.stats small{font-size:11px}body{font-size:15px}th,td{font-size:13px;padding:9px}.note{min-width:205px}}
@media print{body{background:white}nav,.selector{display:none}.scroll,.chart{overflow:visible}section{border:0;padding:13px 0}table{font-size:10px}td,th{padding:6px;font-size:10px}td small,.note{font-size:10px}tr,h2,.cards{break-inside:avoid}h2,h3{break-after:avoid}}

.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:14px 0 18px}.pair figure{margin:0;border:1px solid #d5e0e5;padding:12px 8px;border-radius:8px}.pair svg{width:100%;min-width:0}.key{display:flex;flex-wrap:wrap;gap:12px;font-size:14px;color:#496073}.key b{color:#00796a}.key span{color:#385478;font-weight:650}figcaption{text-align:center;font-weight:670}details{background:#f4f8f8;padding:16px;border-radius:8px}details[open] summary{margin-bottom:14px}.scroll:focus{outline:2px solid #0e7e6a}li{margin-bottom:.55em}ul{padding-left:22px}th{white-space:normal;vertical-align:bottom}tr:nth-of-type(even) td{background:#f5f8fa}#s5{border-top:5px solid #138676}.foot{line-height:1.75}section{scroll-margin:12px}nav{gap:16px}nav a{white-space:nowrap}strong{font-weight:680}
@media(max-width:770px){.pair{grid-template-columns:1fr}.scroll{border-right:4px solid #a2c6c1}nav{flex-wrap:wrap;gap:7px 17px}li{margin-bottom:11px}thead th{min-width:95px}thead th:first-child{min-width:140px}td:first-child{min-width:145px;max-width:175px;white-space:normal}.cards b{font-size:21px}.cards>div{line-height:1.95}.cards>div:after{content:'';display:table;clear:both}}
@media print{body{font-size:11px}header{color:#102e41;background:white}header p,.cards b,.cards>div,header .tag{color:#102e41}.cards>div{background:white;border:1px solid #d1dce0}.cards b{font-size:19px}section{margin-bottom:5px}.pair,figure{break-inside:avoid}h1{font-size:29px}h2{font-size:20px}h3{font-size:17px}th{white-space:normal}summary{display:none}.foot{display:none}.scroll{overflow:visible}td,th{font-size:9px}table{white-space:normal}}


#s0,#explore{border-top:5px solid #138676}.cards>div{line-height:1.55}.cards b{margin-bottom:4px}#s0 p:first-child{font-size:1.09em}#s0 p:last-child{margin-bottom:0}#s1 tbody tr:nth-child(3) td,#s2 tbody tr:nth-child(1) td{background:#e2f5ef}.controls{display:grid;grid-template-columns:1fr 1.35fr 2fr;gap:12px;margin:17px auto}.controls label{font-size:14px;min-width:0}#explore select{font-size:15px;max-width:100%;width:100%;text-overflow:ellipsis}.stats{margin:14px auto}.stats b{font-size:24px}.axis{display:grid;grid-template-columns:105px 1fr 48px;align-items:center;font-size:13px;font-weight:650;gap:7px;margin:9px auto}.axis span:last-child{text-align:right}.bar{height:13px;overflow:hidden;border-radius:4px;background:#dce7ed}.bar i{display:block;background:#238774;height:100%}.axis:nth-child(2) i{background:#466880}#compare{color:#102f3f;margin:18px auto 10px}.score{color:#145c50}#stats{grid-template-columns:repeat(3,minmax(0,1fr))}#s2 td,#s1 td{white-space:normal}#s1 td:first-child,#s2 td:first-child{min-width:112px}#comparetable td:first-child{min-width:125px}#comparetable tr:last-child td{background:#edf5f4}.focus{display:grid;grid-template-columns:1fr 1fr;gap:12px}.focus>div{border:1px solid #d5e0e5;padding:16px;border-radius:9px}.focus h3{margin:0 0 8px;font-size:18px}.focus p{font-size:14px;color:#425969;margin:7px 0}.hint{margin-bottom:0}#summary{font-size:14px} @media(max-width:700px){.controls,.focus{grid-template-columns:1fr}.stats b{font-size:18px}.stats>div{word-wrap:break-word}.cards>div{line-height:1.9}.cards b{margin-bottom:0}td:first-child{min-width:120px}.axis{grid-template-columns:89px 1fr 38px;font-size:12px}.controls label{display:block}}@media print{#explore,nav{display:none}tbody tr{break-inside:avoid}}"""
data={};fields='cagr dd90 cost lag joint entroRischio conAggiunta deltaBase sopraBase attivazioni ordini cagr58 deltaU'.split()
for m in ['TR','USA','EU','TUTTI']:
 d=pd.read_csv(D/'out'/('conto_'+m+'.csv.gz'));data[m]={}
 for k,sub in d.groupby('taglia'):
  assert len(sub)==336
  names=list(sub.strategia.unique());modes=list(sub.modo.unique())
  assert [(n,w) for n in names for w in modes]==list(zip(sub.strategia,sub.modo))
  data[m][int(k)]=sub[fields].round(7).to_numpy().reshape(16,21,len(fields)).tolist()
modes_it=['Nessuna modifica','R · Difesa','O · Solo pesi','X · Difesa e pesi','P · Persistenza','N · Beneficio previsto','RP · Due filtri','ON · Pesi con beneficio','C · RP e O','CN · RP e ON','R e ON','P e O','P e ON','N e O','N e ON','O_7 · Pesi con calendario','P_7 · Difesa con calendario','PO_7 · Entrambi con calendario','O nativo con calendario','P nativo con calendario','PO nativo con calendario']
def opts(items,sel):
 return ''.join(f'<option value="{i}"'+(' selected' if i==sel else '')+'>'+s+'</option>' for i,s in enumerate(items))
explore="""<section id="explore" hidden><div class="tag">Confronto interattivo &nbsp; / &nbsp; 336 combinazioni</div><h2>Quale effetto ha il riesame?</h2>
<p>Scegli una strategia e una regola settimanale. Le tre righe della tabella usano gli stessi prezzi, costi e intervalli. Le regole native ristimano gli avvisi sulla strategia scelta.</p>
<div class="controls"><label>Mercato<select id="market"><option>TR</option><option>USA</option><option>EU</option><option value="TUTTI">Tutti i 270 panieri</option></select></label>
<label>Universo<select id="sample"><option value="0">Tutti i panieri</option><option value="40">Panieri al 40%</option><option value="60">Panieri al 60%</option><option value="80">Panieri all’80%</option><option value="100">Catalogo intero</option></select></label>
<label>Strategia<select id="strategy">"""+opts(names,4)+"""</select></label></div><label>Modalità di riesame<select id="mode">"""+opts(modes_it,15)+"""</select></label>
<div aria-live="polite"><div id="stats" class="stats"></div><p id="summary"></p></div>
<div class="scroll" tabindex="0"><table id="comparetable"><thead><tr><th>Conto</th><th>CAGR</th><th>Costo doppio</th><th>Ritardo</th><th>Combinato</th><th id="ddtitle">Perdita P90</th><th>CAGR 58 mesi</th><th>Ordini</th></tr></thead><tbody id="lines"></tbody></table></div>
<div class="focus"><div><h3>Entro il limite di perdita</h3><div id="limit"></div><p>Al massimo un punto di perdita aggiuntiva rispetto a UNICA, in ogni scenario.</p></div><div><h3>Tutti i filtri economici</h3><div id="pass"></div><p>È inclusa la condizione che la modifica migliori la propria base. UNICA da sola è il riferimento.</p></div></div>
<p class="hint">Per i panieri, rendimenti e ordini sono mediane, la perdita è il 90° percentile. Per il catalogo, ogni misura riguarda un singolo conto. I dati sono storici e arrotondati.</p></section>"""
code="""const db=DATA;
const ids=['market','sample','strategy','mode'], el=id=>document.getElementById(id);
const fmt=(x,n=2)=>x.toLocaleString('it-IT',{minimumFractionDigits:n,maximumFractionDigits:n});
const pct=x=>fmt(100*x)+'%', pts=x=>(x>0?'+':'')+fmt(x*100)+' punti';
const card=(x,y)=>'<div><b>'+x+'</b>'+y+'</div>';
function redraw(){
 const market=el('market').value, all=market==='TUTTI';
 if(all)el('sample').value='0';
 el('sample').disabled=all;
 const tag=el('sample').value,i=+el('strategy').value,h=+el('mode').value;
 const n=all?270:tag==='100'?1:tag==='0'?90:30;
 const rows=db[market][tag],x=rows[i][h],u=rows[0][0],b=rows[i][0];
 const name=el('strategy').selectedOptions[0].textContent;
 el('stats').innerHTML=card(pct(x[0]),'CAGR scelto')+card(pts(x[7]),'Scarto dalla propria base')+card(pts(x[12]),'Scarto da UNICA');
 el('summary').textContent=(n===1?'Un solo conto. ':n+' panieri. ')+(h?('Modifiche '+(n>1?'mediane ':'')+'nel periodo '+fmt(x[9],x[9]%1?1:0)+'. '+(n>1?'Migliorano '+x[8]+' panieri rispetto alla base.':'') ):'È selezionata la strategia di partenza.');
 el('ddtitle').textContent=n===1?'Perdita massima':'Perdita P90';
 const labels=['UNICA',name+' base',name+' scelto'];
 el('lines').innerHTML=[u,b,x].map((r,j)=>'<tr><td>'+labels[j]+'</td>'+[0,2,3,4,1,11].map(k=>'<td>'+pct(r[k])+'</td>').join('')+'<td>'+fmt(r[10],r[10]%1?1:0)+'</td></tr>').join('');
 const bar=(title,v)=>'<div class="axis"><span>'+title+'</span><span class="bar"><i style="width:'+100*v/n+'%"></i></span><span>'+v+'/'+n+'</span></div>';
 for(const [which,k] of [['limit',5],['pass',6]]) el(which).innerHTML=bar('Base',b[k])+bar('Selezione',x[k]);
 el('explore').hidden=false;
}
ids.forEach(k=>el(k).addEventListener('change',redraw));redraw();""".replace('DATA',json.dumps(data,allow_nan=False,separators=(',',':')))
nav=['Sintesi','Strategie','Settimane','Singole date','Stabilità','Decisione']
page=f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ET188 · Confronto delle strategie</title><style>{style}</style></head>
<body><header><div><div class="tag">Perseo ETF &nbsp; / &nbsp; ET188 &nbsp; / &nbsp; 21 dicembre 2026</div><h1>Quali strategie portare alla verifica finale?</h1>
<p>16 strategie, 21 modalità e quattro scenari di esecuzione. Priorità a Trade Republic. Studio storico su 34 mesi.</p>
<div class="cards"><div><b>E0013</b>Supera i tre cataloghi senza modifiche</div><div><b>32 su 90</b>Panieri TR idonei con UNICA e O_7</div><div><b>+1,14 punti</b>Perdita in più di E0414 sul catalogo TR</div></div></div></header>"""
page+='<nav>'+''.join(f'<a href="#s{i}">{s}</a>'+('<a href="#explore">Simulazioni</a>' if i==0 else '') for i,s in enumerate(nav))+'</nav><main>'
for i,s in enumerate(parts):
 page+=f'<section id="s{i}">'+(('<h2>'+s) if i else s)+'</section>'
 if not i:page+=explore
page+='</main><script>'+code+'</script></body></html>'
Path(sys.argv[1]).write_text(page,encoding='utf-8')
