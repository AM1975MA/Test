import subprocess,pathlib,json,csv
p=pathlib.Path('et209')
body=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',str(p/'README.md')]).decode()
data=list(csv.DictReader(open(p/'aree.csv')))
head="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ET209 · Selezione a pari rischio</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:930px;padding:24px;color:#183346;background:#fbfcfe;font:17px/1.53 system-ui,sans-serif}
header{color:#046858;font-weight:750;letter-spacing:2px;font-size:13px;border-bottom:2px solid #046858;padding:8px 0}
h1,h2{line-height:1.13;text-wrap:balance;letter-spacing:-.03em}h1{font-size:clamp(34px,5vw,53px)}h2{font-size:27px;margin:42px 0 18px}
a{color:#056451}strong{color:#0a3e50}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.3}
td,th{padding:10px 9px;border-bottom:1px solid #cddbe0;font-variant-numeric:tabular-nums}thead{background:#e3efee}tr:nth-child(even){background:#f0f5f7}
.wrap{overflow:auto}section{padding:20px;border:1px solid #c3d6d9;border-radius:12px;background:white}select{font:inherit;border:1px solid #97abad;background:white;padding:6px;border-radius:6px;max-width:100%;color:#183346}
label{display:inline-block;margin:0 12px 10px 0}#detail{font-variant-numeric:tabular-nums;font-weight:bold;font-size:22px;margin-top:8px}
small{display:block;color:#405d6c}.bar{height:13px;border-radius:2px;background:#156e67}.row{display:grid;grid-template-columns:110px 1fr 76px;gap:6px;align-items:center;font-size:15px;margin-top:12px}.row b{text-align:right}
@media(max-width:600px){body{padding:15px;font-size:16px}td,th{font-size:13px;padding:8px 5px}section{padding:12px}.row{grid-template-columns:86px 1fr 65px;font-size:14px}}
@media print{body{font-size:12px;padding:0}section{display:none}h2{font-size:18px;break-after:avoid}h1{font-size:26px}table{break-inside:avoid;font-size:11px}td,th{padding:5px}}
</style><header>PERSEO &nbsp; / &nbsp; RICERCA ETF &nbsp; • &nbsp; L07–L10</header><main>"""
box="""<section aria-label="Confronto interattivo"><label>Area <select id="area"><option>TR</option><option>USA</option><option>EU</option></select></label>
<label>Gestione <select id="styleSel"><option value="P">50/50 a pari rischio</option><option value="V">UNICA a pari rischio</option><option value="U">UNICA ordinaria</option></select></label>
<div><label>Variante <select id="model"><option value="C">Filtro 0,80</option><option value="D">Soglia adattiva</option><option value="N">Penalità sul rango</option><option value="T">Penalità sui due</option><option value="J">Scelta congiunta</option><option value="H">Ridge 1</option><option value="L">Ridge 0,01</option><option value="M">Momentum</option></select></label></div>
<small>CAGR mediano dei 90 panieri</small><div id="bars"></div><div id="detail" aria-live="polite"></div><small id="foot"></small></section>
<script>
const data=DATA,el=id=>document.getElementById(id),fmt=x=>Number(x).toFixed(2).replace('.',',').replace('-','−');
function draw(){const get=k=>data.find(x=>x.area==el('area').value&&x.gestione==el('styleSel').value&&x.modello==k),a=get('R'),b=get(el('model').value);
el('bars').innerHTML=[a,b].map((x,i)=>'<div class="row"><span>'+(i?'Variante':'Ridge 0,1')+'</span><div class="bar" style="width:'+Math.abs(x.mediana)*4+'%;background:'+(x.mediana<0?'#ab452d':i?'#107264':'#44647b')+'"></div><b>'+fmt(x.mediana)+'%</b></div>').join('');
el('detail').textContent=(b.delta>0?'+':'')+fmt(b.delta)+' pp · '+b.vittorie+'/90 vittorie';
el('foot').textContent='Scarto mediano appaiato. Calo massimo mediano dal '+fmt(a.calo)+'% al '+fmt(b.calo)+'%. Volatilità dal '+fmt(a.vol)+'% al '+fmt(b.vol)+'%. Le barre mostrano il valore assoluto, in rosso le perdite.'}
document.querySelectorAll('select').forEach(e=>e.onchange=draw);draw()
</script>""".replace('DATA',json.dumps(data))
body=body.replace('<table','<div class="wrap"><table').replace('</table>','</table></div>').replace('<h2',box+'<h2',1)
pathlib.Path('/mnt/data').mkdir(exist_ok=True)
pathlib.Path('/mnt/data/Perseo_ET209.html').write_text(head+body+'</main></html>')
