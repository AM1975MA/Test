from pathlib import Path
import markdown2,pandas as pd
p=Path('p15m')
s=markdown2.markdown((p/'README.md').read_text(),extras=['tables','header-ids'])
s=s.replace('<table>', '<div class="scroll"><table>').replace('</table>','</table></div>')
d=pd.read_csv(p/'metrics.csv').query("ix=='all' and model=='RGVP'")
groups={'day0':'Lunedì','day1':'Martedì','day2':'Mercoledì','day3':'Giovedì','day4':'Venerdì','vol0':'Volatilità bassa','vol1':'Volatilità alta','part0':'Partecipazione ≤ 50%','part1':'Partecipazione > 50%','year2024':'2024','year2025':'2025','year2026':'2026 fino a ottobre'}
extra='<section><h3>Esplora il modello giornaliero</h3><p>Seleziona un catalogo per confrontare giorni, regimi e anni. La riga centrale delle barre indica lo zero. A destra il modello migliora sulla frequenza storica.</p>'
for a in ['TR','USA','EU']:
 extra+=f'<button onclick="show(this)" data-name="{a}" aria-pressed="{str(a=="TR").lower()}">{a}</button>'
for a in ['TR','USA','EU']:
 extra+=f'<div id="{a}" '+('' if a=='TR' else 'hidden')+'><div class="scroll"><table><thead><tr><th>Segnale</th><th>Date</th><th>Rialzi</th><th>BA</th><th>Δ Brier</th><th>Vantaggio</th></tr></thead><tbody>'
 for k,label in groups.items():
  r=d[(d.area==a)&(d.group==k)].iloc[0];g=r.gain
  extra+=f'<tr><td>{label}</td><td>{r.n}</td><td>{100*r.rate:.2f}%</td><td>{100*r.BA:.2f}%</td><td>{g:+.6f}</td>'.replace('.',',')+f'<td><div class="rail"><i style="left:{50+min(0,g)*14000}%;width:{abs(g)*14000}%;background:{"#007469" if g>0 else "#bd542c"}"></i></div></td></tr>'
 extra+='</tbody></table></div></div>'
extra+='</section><script>function show(b){document.querySelectorAll("button").forEach(v=>{v.setAttribute("aria-pressed",v===b);document.getElementById(v.dataset.name).hidden=v!==b})}</script>'
s=s.replace('<h3 id="robustezza',extra+'<h3 id="robustezza')
assert 'onclick' in s
html="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · Mercato a due sedute</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#1a3347;background:#f6f7f5;font:17px/1.6 system-ui,sans-serif}main{max-width:980px;margin:auto;background:white;padding:clamp(18px,5vw,62px);border-top:7px solid #08786d}header{font-weight:750;color:#006e62;letter-spacing:.13em;font-size:13px}h1,h2,h3{line-height:1.16;letter-spacing:-.03em}h1{font-size:clamp(30px,5vw,49px);margin:.5em 0}h1+p{font-size:1.17em}h2{border-top:1px solid #c1d9d4;padding-top:1em;margin-top:1.65em;font-size:1.63em}h3{margin:1.4em 0 .7em;font-size:1.25em}a{color:#00685e;text-underline-offset:3px}strong{color:#0a4451}li{margin:10px 0}.scroll{overflow:auto;margin:20px 0}table{width:100%;border-spacing:0;font:14px/1.42 system-ui;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:10px 9px;border-bottom:1px solid #dfe8e9;white-space:nowrap}th:first-child,td:first-child{text-align:left;white-space:normal;min-width:108px}th{background:#183c50;color:white;white-space:normal}tbody tr:nth-child(even){background:#f1f6f5}section{border:1px solid #bdd6d3;border-radius:12px;padding:18px}section h3{margin-top:0}button{background:white;border:1px solid #007469;border-radius:24px;color:#007469;font:bold 15px system-ui;padding:9px 22px;margin:0 6px 0 0;cursor:pointer}button[aria-pressed=true]{color:white;background:#007469}.rail{width:100%;min-width:116px;position:relative;background:linear-gradient(to right,#e3e9ee 49.5%,#446474 49.5%,#446474 50.5%,#e3e9ee 50.5%);height:14px}.rail i{position:absolute;height:10px;top:2px}section tr:nth-child(6) td,section tr:nth-child(10) td{border-top:2px solid #798c97}@media(max-width:600px){body{font-size:16px}td,th{font-size:13px;padding:8px 6px}section{padding:10px}button{padding:8px 16px}}@media print{main{padding:0}body{font-size:11pt}table{font-size:9pt}h2,h3{break-after:avoid}.scroll{break-inside:avoid;overflow:visible}section{display:none}}
</style><main><header>PERSEO ETF　/　RICERCA L04　/　24 DIC 2026</header>"""+s+"</main></html>"
Path('Perseo_L04P15M.html').write_text(html)
