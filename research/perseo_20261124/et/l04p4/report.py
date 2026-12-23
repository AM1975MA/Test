from pathlib import Path
import pandas as pd,markdown2,json,re
p=Path('p4')
base='https://github.com/AM1975MA/Test/blob/c6bbaec6da48752060d73281183d47729f86f2e2/research/perseo_20261124/et/l04p4/'
body=markdown2.markdown((p/'README.md').read_text(),extras=['tables'])
body=re.sub(r'href="([^":]+\.(?:csv|txt|md))"',lambda a:'href="'+base+a[1]+'"',body)
body=body.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
data=pd.read_csv(p/'origins.csv').to_json(orient='records')
head="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · L04P4</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#163044;background:#f2f5f5;font:16px/1.58 system-ui,sans-serif;font-variant-numeric:tabular-nums}main{max-width:1070px;margin:auto;padding:20px}header{background:#102e43;color:white;border-radius:20px;padding:clamp(20px,4vw,50px)}header small{font-weight:bold;letter-spacing:2px;color:#92e0d2}h1{font-size:clamp(30px,5vw,47px);max-width:820px;line-height:1.08;letter-spacing:-.03em}header p{max-width:750px;color:#d7e8ef}h2,h3{line-height:1.22;letter-spacing:-.02em}h2{font-size:26px;margin:6px 0 16px}article h2,article h3{margin-top:32px;padding-top:24px;border-top:1px solid #d6e5e9}h3{font-size:21px}article,section{margin:18px 0;background:white;border-radius:18px;padding:clamp(15px,3vw,34px)}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.grid>div{background:#f2f7f7;border-radius:10px;padding:14px}.grid strong{float:right;color:#087164}svg{display:block;width:100%;margin:12px 0}a{color:#006c65;text-underline-offset:3px}label{display:inline-grid;gap:3px;margin:5px 13px 10px 0;font-weight:600;font-size:14px}select,input{font:inherit;background:#edf5f5;color:#10354e;border:1px solid #bdd2d5;border-radius:6px;padding:8px;accent-color:#077268}small{color:#546d79}table{width:100%;border-collapse:collapse;font-size:14px;text-align:right}th,td{border-bottom:1px solid #dce5ec;padding:9px 10px}th{background:#153952;color:#fff;line-height:1.2;font-size:13px}td:first-child,th:first-child{text-align:left;white-space:nowrap}tr:nth-child(even){background:#f2f7f7}.scroll{overflow:auto}#note{background:#fff3dc;border-left:4px solid #dc8c25;padding:12px;margin:16px 0}#compare td:last-child{font-weight:700;color:#116054}.tip{font-size:14px}summary{cursor:pointer;font-weight:bold;color:#086459;padding:14px 0}@media(max-width:680px){main{padding:10px}.grid{grid-template-columns:1fr}td,th{padding:8px 6px}body{font-size:15px}}@media print{body{font-size:11pt;background:white}main,article,section{padding:0}header{color:#123;background:white;padding:0}header p,header small{color:#123}table{font-size:9pt}th{color:#123}tr,.grid{break-inside:avoid}a{color:inherit}.scroll{overflow:visible}}
#compare td:last-child{color:inherit}tr.sel td{background:#d7efe8;font-weight:700}.grid b{display:block;font-size:34px;line-height:1.35}.grid p{font-size:14px;margin:0}#compare td:nth-child(2){min-width:100px}td i{display:block;border-radius:4px;height:4px;margin:3px 0;background:#087868}td.warn{color:#a03915}td.warn i{background:#c64e25}
@media(max-width:680px){.grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:5px}.grid>div{padding:9px}.grid b{font-size:23px}.grid p{font-size:12px}label,select{max-width:100%}} 
</style><main><header><small>PERSEO ETF &nbsp; / &nbsp; L04P4 &nbsp; · &nbsp; 24 DIC 2026</small><h1>Quali inversioni si perdono quando si filtra il segno?</h1><p>Su TR il filtro combinato evita 11 falsi cambi, ma perde 11 inversioni riconosciute dal settore. Le due nuove inversioni individuate riducono a nove la perdita netta.</p><small>34 RINNOVI PER MERCATO &nbsp; · &nbsp; GEN 2024 – OTT 2026</small></header>
<section><h2>Confronto con il settore S</h2><p>P richiede che rimanga almeno metà dei vicini. R richiede scambi regolari. PR impone entrambi. RiskPR aggiunge una soglia di dieci punti sul vantaggio stimato della prosecuzione rispetto all’inversione.</p>
<label>Mercato<select id="market"><option>TR</option><option>USA</option><option>EU</option></select></label>
<label>Selezione<select id="group"><option value="A2_dec">Decile A2</option><option value="cat">Catalogo</option></select></label>
<label>Esiti<select id="target"><option value="Q">Originali Q</option><option value="EQ17">Rivisti EQ17</option></select></label>
<label>Filtro<select id="method">OPTIONS</select></label>
<div class="grid"><div><p>Falsi evitati</p><b id="avoid">11</b></div><div><p>Esatte perse</p><b id="lost">11</b></div><div><p>Nuove esatte</p><b id="gain">2</b></div></div>
<div id="note" aria-live="polite">PR modifica 46 previsioni in 14 date e conserva 135 delle 146 inversioni esatte di S.</div>
<div class="scroll"><table id="compare"><thead><tr><th>Metodo</th><th>Falsi</th><th>Danni</th><th>Esatte</th><th>Perse</th><th>Nuove</th><th>Acc. bilanciata</th></tr></thead><tbody>TABLE</tbody></table></div>
<p class="tip">Le barre sono proporzionali al massimo di ciascuna colonna. Un numero negativo di falsi evitati indica un aumento. La riga S è il riferimento. Le inversioni perse sono quelle che S riconosce e il metodo omette.</p>
<details><summary>Come leggere le varianti</summary><p>StopV3 mantiene l’ultimo verso realizzato al rientro del gruppo, se il settore era corretto e ora propone di cambiare. Own aggiunge la sola regolarità del ticker. Legacy richiede persistenza e regolarità estesa come in L04P3. NotPR applica il veto quando manca almeno un requisito. PR30 e PR70 cambiano la soglia del 50%. Risk usa solo il margine di probabilità oltre a StopV3.</p></details></section>
<section><h2>Quanto dipende dal 2025?</h2><p>Falsi cambi su TR A2 per anno di arrivo. La variante probabilistica coincide con S nel 2024 e nel 2026. Le due date determinanti sono il 4 agosto e il 3 settembre 2025.</p><div class="grid">BARS</div><small>Il 2026 comprende dieci rinnovi. Confrontare i metodi all’interno della stessa annata.</small></section>
"""
q=[x for x in json.loads(data) if x['m']=='TR' and x['g']=='A2_dec' and x['target']=='Q']
def row(x):
    return '<tr>'+''.join('<td>'+str(s)+'</td>' for s in [x['method'],x['false'],x['harm'],x['exact'],x['lost'],x['gained'],('%.2f'%x['BA']).replace('.',',')+'%'])+'</tr>'
options=''.join('<option'+(' selected' if x['method']=='PR' else '')+'>'+x['method']+'</option>' for x in q[1:])
annual=pd.read_csv(p/'annual.csv').query("m=='TR' and g=='A2_dec'").set_index(['year','method'])
bars=''
for year in [2024,2025,2026]:
    bars+=f'<div><b style="font-size:18px">{year}</b>'
    for k,color in [('S','#425f79'),('PR','#0a7b71'),('RiskPR','#9e621b')]:
        v=int(annual.loc[(year,k),'false'])
        bars+=f'<p>{k} <strong style="color:{color}">{v}</strong></p><div style="background:{color};height:7px;border-radius:4px;width:{v/1.8:.2f}%;margin:2px 0 8px"></div>'
    bars+='</div>'
head=head.replace('OPTIONS',options).replace('TABLE',''.join(row(x) for x in q)).replace('BARS',bars)
js="""<script>
const data=DATA,el=id=>document.getElementById(id),fmt=x=>x.toLocaleString('it-IT',{maximumFractionDigits:2});
function draw(){
 const d=data.filter(o=>o.m===el('market').value&&o.g===el('group').value&&o.target===el('target').value),s=d[0],x=d.find(o=>o.method===el('method').value);
 el('avoid').textContent=fmt(s.false-x.false);el('lost').textContent=fmt(x.lost);el('gain').textContent=fmt(x.gained);
 el('note').textContent=x.method+' modifica '+x.changes+' previsioni su '+fmt(s.n)+' in '+x.days+' date. Conserva '+(s.exact-x.lost)+' delle '+s.exact+' inversioni esatte di S. Coppie stabili '+fmt(s.stable)+', inversioni reali '+fmt(s.reversed)+'.'+(x.changes===0?' Il filtro non interviene.':'');
 const bar=(o,f)=>'<td class="'+(f==='lost'&&o.lost?'warn':'')+'">'+fmt(o[f])+'<i style="width:'+100*o[f]/Math.max(1,...d.map(v=>v[f]))+'%"></i></td>';
 el('compare').tBodies[0].innerHTML=d.map(o=>'<tr class="'+(o===x?'sel':'')+'"><td>'+o.method+'</td>'+['false','harm','exact','lost','gained'].map(f=>bar(o,f)).join('')+'<td>'+fmt(o.BA)+'%</td></tr>').join('')
}
document.querySelectorAll('select').forEach(t=>t.onchange=draw);draw()
</script>""".replace('DATA',data)
Path('Perseo_L04P4.html').write_text(head+'<article><h2>Esito del walk-forward</h2><p>Test da gennaio 2024 a ottobre 2026, dopo 21 date di avvio. Il rapporto seguente riporta i risultati fissi della prova. Le selezioni in alto modificano solo il confronto interattivo.</p>'+body.split('</h1>',1)[1]+'</article></main>'+js+'</html>')
