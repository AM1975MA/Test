"""Rapporto HTML con grafici vettoriali dai due percorsi del catalogo TR."""
from pathlib import Path
import numpy as np
import sys,re,subprocess
D=Path(__file__).resolve().parent
url='https://github.com/AM1975MA/Test/blob/7424b0b59fa56bf861e07063358ca1d2716db4da/research/perseo_20261124/et/et186/'
main=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',str(D/'README.md')],text=True)
main=main.replace('href="','href="'+url).replace('<table>','<div class="scroll" tabindex="0"><table>').replace('</table>','</table></div>')
main=main.replace('<p><a href=', '<p class="foot"><a href=')
parts=re.split(r'<h2 id="[^"]+">',main)
assert len(parts)==6
t=np.load(D.parent/'tmp186/percorsi_TR.npz');d=t['dates'];nv=t['nav'][0,[0,7]]
def fig(tag,h,scale,step):
 k=np.flatnonzero(d==tag)[0];r=(nv[:,k:k+6]/nv[:,k,None]-1)*100
 x=lambda i:53+66*i
 y=lambda v:126-92*v/scale
 fmt=lambda v:f'{v:+.2f}%'.replace('.',',').replace('-','−')
 html=f'<figure><figcaption>{h}</figcaption><svg viewBox="0 0 472 262" role="img" aria-label="Rendimento cumulato da apertura a apertura in sei date del catalogo TR. {h}. DIN {fmt(r[0,-1])}, W {fmt(r[1,-1])} alla fine."><g font-family="system-ui,sans-serif" font-size="13">'
 for v in range(-scale,scale+1,step):
  line='#91a5b0' if v==0 else '#e2eaed'
  html+=f'<path d="M47 {y(v)} H389" fill="none" stroke="{line}"/><text x="40" y="{y(v)+4}" fill="#405769" text-anchor="end">{v}%</text>'
 for i,dt in enumerate(d[k:k+6]):html+=f'<text x="{x(i)}" y="245" text-anchor="middle" fill="#405769">{dt[8:]}/{dt[5:7]}</text>'
 for j,c in enumerate(['#385478','#00796a']):
  path=' '.join(f'{x(i)},{y(v):.2f}' for i,v in enumerate(r[j]))
  dash='stroke-dasharray="6 4"' if j==0 else ''
  html+=f'<polyline points="{path}" stroke="{c}" fill="none" stroke-width="3" {dash}/>'
  for i,v in enumerate(r[j]):html+=f'<circle cx="{x(i)}" cy="{y(v):.2f}" r="3.6" fill="{c}"/>'
  html+=f'<text x="394" y="{y(r[j,-1])+4:.2f}" fill="{c}" font-weight="bold">{fmt(r[j,-1])}</text>'
 return html+'</g></svg></figure>'
charts='<div class="key"><b>━ W con interventi</b><span>┄ DIN di base</span> Variazione cumulata dall’apertura iniziale</div><div class="pair">'+fig('2025-04-14','Difesa · aprile 2025',6,3)+fig('2026-01-12','Opportunità · gennaio 2026',2,1)+'</div>'
parts[3]=parts[3].replace('<p><strong>14 aprile',charts+'<p><strong>14 aprile')
parts[0]=re.sub('<h1.*?</h1>','',parts[0])
assert charts in parts[3]
parts[2]=parts[2].replace('<h3 id="quanto-è-solido-il-segnale">Quanto è solido il segnale?</h3>','<details><summary>Quanto è solido il segnale? Apri il confronto statistico</summary>')+'</details>'
parts[3]=re.sub(r'<h3 id="stabilità-e-costi">Stabilità e costi</h3>','<details><summary>Finestre, mercati e costi di esecuzione</summary>',parts[3])+'</details>'
assert parts[3].count('<details>')==1
style="""*{box-sizing:border-box}body{margin:0;background:#f2f4f4;color:#163244;font:16px/1.53 system-ui,-apple-system,Arial,sans-serif;font-variant-numeric:tabular-nums}h1,h2,h3,p{margin:0 0 14px}h1,h2,h3{line-height:1.13;letter-spacing:-.03em}h1{font-size:clamp(34px,5vw,56px);max-width:880px}h2{font-size:clamp(23px,3vw,32px)}h3{font-size:21px;margin-top:24px}p{max-width:940px}a{color:#08665d;text-underline-offset:3px}header{background:#102e41;color:#fff;border-top:6px solid #31b79b}header>div,main,nav{max-width:1130px;margin:auto;padding:28px 25px}header>div{padding-top:40px;padding-bottom:38px}header p{font-size:18px;color:#d5e7ee}nav{display:flex;gap:22px;overflow:auto;white-space:nowrap;font-size:14px;padding-block:16px;font-weight:650}nav a{text-decoration:none}main{padding-top:0}section{border:1px solid #dce5e7;background:white;padding:28px 30px;border-radius:12px;margin-bottom:18px}.tag{font-weight:730;font-size:12px;letter-spacing:.11em;text-transform:uppercase;color:#0c7769;margin-bottom:11px}header .tag{color:#7fe4cf}small,.small{display:block;color:#506977;font-size:13px;font-weight:400;line-height:1.48}.cards,.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.cards>div{background:#204256;border-radius:9px;padding:14px 18px;font-size:14px;color:#dcebef}.cards b,.stats b{font-size:30px;line-height:1.3;letter-spacing:-.035em;display:block}.cards b{color:#fff}.stats>div{background:#edf5f4;padding:12px 16px;border-radius:9px}.stats b{color:#096858}strong{font-weight:700}.scroll,.chart{overflow:auto;margin:15px 0 12px}.scroll{border:1px solid #e1e9e9;border-radius:8px}table{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap}td,th{padding:10px 12px;text-align:right}th{background:#e8eef0;color:#365465;font-size:12px}td{border-top:1px solid #e7ebed}td:first-child,th:first-child{text-align:left;font-weight:620}tr.good{background:#e7f6ed}tr.warn{background:#fff3df}tr.light{background:#f1f5f7}.note{text-align:left;white-space:normal;min-width:255px;font-size:13px}td:first-child small{max-width:240px;white-space:normal}.hint{background:#edf5f4;padding:16px 19px;border-left:4px solid #128576;font-size:15px;margin-top:15px}.selector{display:grid;grid-template-columns:1fr 1.4fr;gap:15px;margin:17px 0}label{font-weight:650;font-size:14px}select{display:block;width:100%;background:#fff;color:#0d3545;border-radius:6px;border:1px solid #96b0ba;font:inherit;padding:12px 7px;margin-top:4px}svg{display:block;width:100%;min-width:620px}.legend{font-size:14px;font-weight:650;margin:15px 0 0}.legend b{color:#087b6b}.legend span{color:#627c94}.foot{color:#57727b;font-size:13px;margin:17px 0}details{margin-top:13px}summary{cursor:pointer;font-weight:680;color:#0c7163}
@media(max-width:680px){header>div,main,nav{padding:18px 12px}main{padding-top:0}section{padding:18px 14px}.cards,.selector{grid-template-columns:1fr;gap:9px}.cards>div{padding:13px}.cards b{font-size:23px;float:right;margin-left:10px}.stats{gap:5px}.stats>div{padding:8px 6px;font-size:12px}.stats b{font-size:19px}.stats small{font-size:11px}body{font-size:15px}th,td{font-size:13px;padding:9px}.note{min-width:205px}}
@media print{body{background:white}nav,.selector{display:none}.scroll,.chart{overflow:visible}section{border:0;padding:13px 0}table{font-size:10px}td,th{padding:6px;font-size:10px}td small,.note{font-size:10px}tr,h2,.cards{break-inside:avoid}h2,h3{break-after:avoid}}

.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:14px 0 18px}.pair figure{margin:0;border:1px solid #d5e0e5;padding:12px 8px;border-radius:8px}.pair svg{width:100%;min-width:0}.key{display:flex;flex-wrap:wrap;gap:12px;font-size:14px;color:#496073}.key b{color:#00796a}.key span{color:#385478;font-weight:650}figcaption{text-align:center;font-weight:670}details{background:#f4f8f8;padding:16px;border-radius:8px}details[open] summary{margin-bottom:14px}.scroll:focus{outline:2px solid #0e7e6a}li{margin-bottom:.55em}ul{padding-left:22px}th{white-space:normal;vertical-align:bottom}tr:nth-of-type(even) td{background:#f5f8fa}#s5{border-top:5px solid #138676}.foot{line-height:1.75}section{scroll-margin:12px}nav{gap:16px}nav a{white-space:nowrap}strong{font-weight:680}
@media(max-width:770px){.pair{grid-template-columns:1fr}.scroll{border-right:4px solid #a2c6c1}nav{flex-wrap:wrap;gap:7px 17px}li{margin-bottom:11px}thead th{min-width:95px}thead th:first-child{min-width:140px}td:first-child{min-width:145px;max-width:175px;white-space:normal}.cards b{font-size:21px}.cards>div{line-height:1.95}.cards>div:after{content:'';display:table;clear:both}}
@media print{body{font-size:11px}header{color:#102e41;background:white}header p,.cards b,.cards>div,header .tag{color:#102e41}.cards>div{background:white;border:1px solid #d1dce0}.cards b{font-size:19px}section{margin-bottom:5px}.pair,figure{break-inside:avoid}h1{font-size:29px}h2{font-size:20px}h3{font-size:17px}th{white-space:normal}summary{display:none}.foot{display:none}.scroll{overflow:visible}td,th{font-size:9px}table{white-space:normal}}
"""
nav=['Sintesi','Pesi','Avvisi','Risultati','Solo settimane','Decisione']
head="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ET186 · Riesame settimanale su TR</title><style>"""+style+"""</style></head>
<body><header><div><div class="tag">Perseo ETF &nbsp; / &nbsp; ET186 &nbsp; / &nbsp; 21 dicembre 2026</div><h1>Quando conviene riesaminare il portafoglio?</h1>
<p>Riesame settimanale e piano mensile a confronto su 90 panieri Trade Republic. Simulazione storica, 34 mesi.</p>
<div class="cards"><div><b>143</b>Letture extra per conto</div><div><b>93,5%</b>Senza nuove modifiche</div><div><b>+0,07 punti</b>CAGR mediano W rispetto a M</div></div></div></header>"""
page=head+'<nav>'+''.join(f'<a href="#s{i}">{s}</a>' for i,s in enumerate(nav))+'</nav><main>'
for i,s in enumerate(parts):
 page+=f'<section id="s{i}">'+(('<h2>'+s) if i else s)+'</section>'
page+='</main></body></html>'
Path(sys.argv[1]).write_text(page,encoding='utf-8')
