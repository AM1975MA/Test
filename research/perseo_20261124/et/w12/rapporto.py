"""Rapporto HTML autosufficiente. Richiede pandoc e pandas."""
from pathlib import Path
import pandas as pd,numpy as np,subprocess,json
B=Path(__file__).resolve().parent
def convert(file):
    txt=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',str(B/file)]).decode()
    return txt.replace('<table','<div class="scroll"><table').replace('</table>','</table></div>')
main=convert('README.md')
c=pd.read_csv(B/'conti.csv');m=pd.read_csv(B/'mesi.csv')
data={}
for (area,model,scenario),v in m.groupby(['area','modello','scenario']):
    if not (model.endswith('_graduale') or model in ['R10_UNICA','H_E0013','H_E0414','H_S11']):continue
    q=c[(c.area==area)&(c.modello==model)&(c.scenario==scenario)].iloc[0]
    nav=10000*np.exp(np.r_[0,np.cumsum(v.sort_values('mese').logret)])
    assert abs(nav[-1]-q.finale)<1e-6
    data['/'.join([area,model,scenario])]=[round(q.CAGR,5),round(q.DD,5),round(q.finale,2),nav.round(2).tolist()]
style="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · W12</title>
<style>*{box-sizing:border-box}body{margin:0;color:#142e42;background:#f5f6f3;font:17px/1.53 system-ui,sans-serif}
article{max-width:980px;margin:auto;padding:36px 5% 72px;background:white}header{font-weight:750;color:#006e65;font-size:13px;letter-spacing:2px;border-top:5px solid #006e65;padding:20px 0 4px}h1{font-size:clamp(32px,5vw,51px);line-height:1.04;letter-spacing:-.04em;margin:.4em 0}h1+p{font-size:1.19em}h2{font-size:1.5em;letter-spacing:-.03em;line-height:1.2;margin:44px 0 16px;padding-top:22px;border-top:1px solid #b9cac8}a{color:#006e65}table{border-collapse:collapse;min-width:100%;font-size:.87em;font-variant-numeric:tabular-nums}th,td{text-align:right;white-space:nowrap;padding:9px 10px;border-bottom:1px solid #d6e0e0}th{background:#19374a;color:white;font-weight:600}tr:nth-child(even){background:#f1f6f6}th:first-child,td:first-child{text-align:left;white-space:normal;min-width:134px}col{width:auto!important}.scroll{overflow-x:auto;margin:18px 0}section{border:1px solid #b9cac8;padding:18px;border-radius:12px;margin:26px 0;break-inside:avoid}label,small,summary{font-size:14px;font-weight:600}label{display:inline-block;margin:4px 14px 4px 0}select{font:inherit;margin:4px 0;padding:7px;display:block;color:#19374a;background:#eef5f3;border:1px solid #accac5;border-radius:5px;max-width:100%}summary{cursor:pointer;color:#006e65}svg{width:100%;display:block}#legend{font-size:14px;font-weight:700;display:flex;gap:14px;flex-wrap:wrap}details{margin-top:24px}@media(max-width:600px){article{padding:18px 4% 44px}body{font-size:16px}section{padding:10px}label{max-width:100%}th,td{padding:8px 6px}}@media print{article{padding:0}body{font-size:11pt}tr,h2{break-inside:avoid}h2{break-after:avoid}.scroll{overflow:visible}table{font-size:9pt}}</style>
<article><header>PERSEO &nbsp; / &nbsp; ETF &nbsp; · &nbsp; W12</header>"""
chart="""<section><b>Valore del conto alle aperture mensili</b><br>
<label>Mercato<select id="market"><option>TR</option><option>USA</option><option>EU</option></select></label>
<label>Esecuzione<select id="scenario"><option value="base">Base</option><option value="ritardo1">Ritardo di 1 seduta</option><option value="ritardo2">Ritardo di 2 sedute</option><option value="costi30">Costo 30 pb</option><option value="stop50">Stop 50 pb</option><option value="volume1">Limite acquisti 1%</option><option value="combinato">Stress combinato</option></select></label>
<label>Confronto con il selettore completo<select id="model"><option value="noFamES_graduale">Senza E0414 e S11</option><option value="noFamE_graduale">Senza tutte le E0414</option><option value="noS_graduale">Senza S11</option><option value="noE_graduale">Senza E0414 storica</option><option value="noES_graduale">Senza le due storiche</option><option value="H_E0013">E0013 storica fissa</option><option value="H_E0414">E0414 storica fissa</option><option value="H_S11">S11 fissa</option><option value="R10_UNICA">Ridge 0,1 + UNICA fisso</option></select></label>
<div id="legend"></div><svg id="chart" role="img" aria-label="Confronto mensile dei due conti" viewBox="0 0 700 300"></svg>
<small>La fascia grigia indica giugno 2025 – luglio 2026. La perdita massima usa tutte le aperture giornaliere.</small><div class="scroll" id="results" aria-live="polite"></div></section>"""
js="""<script>const data=DATA;
const el=id=>document.getElementById(id),fmt=(x,n=2)=>x.toLocaleString('it-IT',{minimumFractionDigits:n,maximumFractionDigits:n});
function update(){
const market=el('market').value,m=el('model'),sc=el('scenario').value,
names=['Completo',m.selectedOptions[0].textContent],colors=['#007165','#ac481c'],
rows=['tutti_graduale',m.value].map(n=>data[[market,n,sc].join('/')]);
const cap=Math.ceil(Math.max(...rows.flatMap(r=>r[3]))/10000)*10000;
const x=i=>76+599*i/34,y=v=>256-226*v/cap;
let svg='<rect x="'+x(17)+'" width="'+(x(31)-x(17))+'" y="30" height="226" fill="#e9eeef"/>';
for(let i=0;i<5;i++){let v=i*cap/4;svg+='<path d="M76 '+y(v)+'H675" stroke="#c6d6d5"/><text x="69" y="'+(y(v)+6)+'" text-anchor="end">'+fmt(v,0)+'</text>'}
for(let [i,t] of [[0,'Gen 24'],[12,'Gen 25'],[24,'Gen 26'],[34,'Nov 26']])svg+='<text x="'+x(i)+'" y="284" text-anchor="'+(i==34?'end':'middle')+'">'+t+'</text>';
rows.forEach((r,j)=>svg+='<polyline stroke="'+colors[j]+'" fill="none" stroke-width="3.5" stroke-dasharray="'+(j?'8 5':'none')+'" points="'+r[3].map((v,i)=>x(i)+','+y(v)).join(' ')+'"/>');
el('chart').innerHTML='<g font-size="18" fill="#395264">'+svg+'</g>';
el('legend').innerHTML=names.map((n,j)=>'<span style="color:'+colors[j]+'">'+(j?'┅ ':'━ ')+n+'</span>').join('');
el('results').innerHTML='<table><tr><th>Conto</th><th>CAGR</th><th>Perdita max</th><th>Saldo</th></tr>'+rows.map((r,j)=>'<tr><td>'+names[j]+'</td><td>'+fmt(r[0])+'%</td><td>'+fmt(r[1])+'%</td><td>'+fmt(r[2],0)+(market=='USA'?' $':' €')+'</td></tr>').join('')+'</table>'}
document.querySelectorAll('select').forEach(e=>e.onchange=update);update();</script>"""
pos=main.index('<h2')
html=style+main[:pos]+chart+main[pos:]+'<details><summary>Verifica indipendente e riconciliazione</summary>'+convert('revisione.md')+'</details></article>'+js.replace('DATA',json.dumps(data,separators=(',',':')) )+'</html>'
(B.parent/'Perseo_W12.html').write_text(html)
