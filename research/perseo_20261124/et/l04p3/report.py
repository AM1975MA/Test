from pathlib import Path
import pandas as pd,markdown2,json,re
p=Path('p3')
base='https://github.com/AM1975MA/Test/blob/15a98abc65a5b9bca79f7e28f8302350078131bb/research/perseo_20261124/et/l04p3/'
body=markdown2.markdown((p/'README.md').read_text(),extras=['tables'])
body=re.sub(r'href="([^":]+\.(?:csv|txt|md))"',lambda a:'href="'+base+a[1]+'"',body)
body=body.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
data=pd.read_csv(p/'origins.csv').to_json(orient='records')
def curve(m):
    q=pd.read_csv(p/'graphs.csv').query('m==@m').iloc[-34:]
    r=q.kept2/q.old2
    pts=' '.join(f'{4+9*i},{86-80*y:.1f}' for i,y in enumerate(r))
    percent=('%0.1f'%(100*q.kept2.sum()/q.old2.sum())).replace('.',',')
    return f'<div><b>{m}</b> <strong>{percent}%</strong><svg viewBox="0 0 307 92" role="img" aria-label="Persistenza mensile dei legami in {m}"><path stroke="#bcd1d3" stroke-dasharray="3 3" d="M4 6 H301 M4 46 H301 M4 86 H301"/><polyline fill="none" stroke="#097567" stroke-width="2.8" points="{pts}"/></svg><small>Gen 2024 <span style="float:right">Ott 2026</span></small></div>'
plots='<section><h2>Quanti vicini rimangono nel gruppo?</h2><p>Quota dei legami conservati fra le ultime due finestre. Le tre linee orizzontali segnano 100%, 50% e 0%. Il valore in alto riunisce i conteggi delle 34 date.</p><div class="grid">' + ''.join(curve(m) for m in ['TR','USA','EU'])+'</div></section>'
head="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · L04P3</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#163044;background:#f2f5f5;font:16px/1.58 system-ui,sans-serif;font-variant-numeric:tabular-nums}main{max-width:1070px;margin:auto;padding:20px}header{background:#102e43;color:white;border-radius:20px;padding:clamp(20px,4vw,50px)}header small{font-weight:bold;letter-spacing:2px;color:#92e0d2}h1{font-size:clamp(30px,5vw,47px);max-width:820px;line-height:1.08;letter-spacing:-.03em}header p{max-width:750px;color:#d7e8ef}h2,h3{line-height:1.22;letter-spacing:-.02em}h2{font-size:26px;margin:6px 0 16px}article h2,article h3{margin-top:32px;padding-top:24px;border-top:1px solid #d6e5e9}h3{font-size:21px}article,section{margin:18px 0;background:white;border-radius:18px;padding:clamp(15px,3vw,34px)}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.grid>div{background:#f2f7f7;border-radius:10px;padding:14px}.grid strong{float:right;color:#087164}svg{display:block;width:100%;margin:12px 0}a{color:#006c65;text-underline-offset:3px}label{display:inline-grid;gap:3px;margin:5px 13px 10px 0;font-weight:600;font-size:14px}select,input{font:inherit;background:#edf5f5;color:#10354e;border:1px solid #bdd2d5;border-radius:6px;padding:8px;accent-color:#077268}small{color:#546d79}table{width:100%;border-collapse:collapse;font-size:14px;text-align:right}th,td{border-bottom:1px solid #dce5ec;padding:9px 10px}th{background:#153952;color:#fff;line-height:1.2;font-size:13px}td:first-child,th:first-child{text-align:left;white-space:nowrap}tr:nth-child(even){background:#f2f7f7}.scroll{overflow:auto}#note{background:#fff3dc;border-left:4px solid #dc8c25;padding:12px;margin:16px 0}#compare td:last-child{font-weight:700;color:#116054}.tip{font-size:14px}summary{cursor:pointer;font-weight:bold;color:#086459;padding:14px 0}@media(max-width:680px){main{padding:10px}.grid{grid-template-columns:1fr}td,th{padding:8px 6px}body{font-size:15px}}@media print{body{font-size:11pt;background:white}main,article,section{padding:0}header{color:#123;background:white;padding:0}header p,header small{color:#123}table{font-size:9pt}th{color:#123}tr,.grid{break-inside:avoid}a{color:inherit}.scroll{overflow:visible}}
</style><main><header><small>PERSEO ETF &nbsp; / &nbsp; L04P3 &nbsp; · &nbsp; 23 DIC 2026</small><h1>Quanto costa evitare un cambio di segno?</h1><p>Su TR il filtro completo evita 128 errori e perde 127 inversioni a parità di previsione precedente. Il veto limitato a V3 offre un compromesso migliore, fragile sugli scambi regolari.</p><small>34 RINNOVI PER AREA &nbsp; · &nbsp; 55.088 PREVISIONI PER METODO</small></header>
<section><h2>Confronto a parità di punto di partenza</h2><p>Consideriamo le coppie in cui il settore aveva ragione nel primo mese. Modifica il peso del danno per vedere come cambia la perdita totale. Il costo di un'inversione persa vale uno. I segnali rimangono fermi.</p>
<label>Mercato<select id="market"><option>TR</option><option>USA</option><option>EU</option></select></label>
<label>Selezione<select id="group"><option value="A2_dec">Decile A2</option><option value="cat">Catalogo</option></select></label>
<label>Esiti<select id="target"><option value="Q">Originali Q</option><option value="EQ17">Rivisti EQ17</option></select></label>
<label><span>Peso di un danno × <output id="out">1</output></span><input id="weight" type="range" min="0" max="3" step=".1" value="1"></label>
<div id="note" aria-live="polite"></div><div class="scroll"><table id="compare"><thead><tr><th>Metodo</th><th>Danni</th><th>Inversioni perse</th><th>Riconosciute</th><th>Perdita pesata</th></tr></thead><tbody></tbody></table></div>
<p class="tip">Perdita = danni × peso + inversioni perse. Valori più bassi sono preferibili. Le tabelle successive usano la storia propria di ciascun metodo. Cambia quindi il numero di inversioni in cui anche il primo segno era corretto.</p>
<details><summary>Confronta tutti i metodi con la loro storia</summary><div class="scroll"><table id="all"><thead><tr><th>Metodo</th><th>Acc. bilanciata</th><th>Falsi</th><th>Danni</th><th>Esatte</th><th>Secondo segno corretto</th></tr></thead><tbody></tbody></table></div><p class="tip">Hold conserva il verso precedente. Stop blocca ogni cambio dopo un segno corretto del settore. StopV3 interviene solo sul rientro V3. Half è DP a soglia 50%, DPV3 applica DP solo sul rientro. B, D, P, DP e DR sono descritti sotto.</p></details></section>"""
js="""<script>
const data=DATA,el=id=>document.getElementById(id),fmt=x=>x.toLocaleString('it-IT',{maximumFractionDigits:2}),tr=x=>'<tr>'+x.map(s=>'<td>'+s+'</td>').join('')+'</tr>';
function draw(){const d=data.filter(o=>o.m===el('market').value&&o.g===el('group').value&&o.target===el('target').value),w=+el('weight').value,s=d[0];
el('out').textContent=fmt(w);el('note').textContent=fmt(s.oldOKstable)+' prosecuzioni e '+fmt(s.oldOKrev)+' inversioni con primo segno corretto del settore. Esiti disponibili su '+fmt(s.known)+' di '+fmt(s.n)+' previsioni.';
el('compare').tBodies[0].innerHTML=d.filter(o=>['S','V3','StopV3','DP','Half'].includes(o.method)).map(o=>tr([o.method,o.harmS,o.missS,o.exactS,fmt(w*o.harmS+o.missS)])).join('');
el('all').tBodies[0].innerHTML=d.map(o=>tr([o.method,fmt(o.BA)+'%',o.false,o.harm,o.exact+'/'+o.nrev,o.right2+'/'+(o.nstable+o.nrev)])).join('')}
document.querySelectorAll('select,input').forEach(t=>t.oninput=draw);draw()
</script>""".replace('DATA',data)
q=[x for x in json.loads(data) if x['m']=='TR' and x['g']=='A2_dec' and x['target']=='Q']
def row(v):return '<tr>'+''.join('<td>'+str(s)+'</td>' for s in v)+'</tr>'
for table in (''.join(row([x['method'],x['harmS'],x['missS'],x['exactS'],x['L1']]) for x in q if x['method'] in ('S','V3','StopV3','DP','Half')),''.join(row([x['method'],('%.2f'%x['BA']).replace('.',',')+'%',x['false'],x['harm'],str(x['exact'])+'/584',str(x['right2'])+'/1436']) for x in q)):
    head=head.replace('<tbody></tbody>','<tbody>'+table+'</tbody>',1)
head=head.replace('aria-live="polite"></div>','aria-live="polite">TR · 558 prosecuzioni e 337 inversioni dopo un segno corretto del settore. Risultati Q.</div>')
Path('Perseo_L04P3.html').write_text(head+plots+'<article><h2>Risultati e limiti del walk-forward</h2><p>Test da gennaio 2024 a ottobre 2026, dopo 21 date di avvio. Estremo se il rendimento assoluto raggiunge il 3% in 20 sedute. Ogni data usa solo indicatori e risultati conclusi prima dell’apertura. Dieci rinnovi con esito precedente aperto mantengono S. Lo storico è già stato studiato.</p>'+body.split('</h1>',1)[1]+'</article></main>'+js+'</html>')

