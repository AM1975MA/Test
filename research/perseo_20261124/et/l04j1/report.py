import subprocess,pandas as pd
from pathlib import Path
src=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none','J1/README.md']).decode()
src=src.replace('<table','<div class="scroll"><table').replace('</table>','</table></div>')
data=pd.read_csv('J1b_risultati.csv').query("group=='F7' and period=='full'").set_index('area')
chart='<section><small>F7 &nbsp; / &nbsp; ERRORE DI PROBABILITÀ</small><h3>Quanto migliora la stima del catalogo?</h3><div class="switch" role="group" aria-label="Area">'
for m in data.index:chart+=f'<button onclick="choose(this)" aria-pressed="{str(m=="TR").lower()}">{m}</button>'
chart+='</div>'
for m,r in data.iterrows():
 chart+=f'<div class="area" id="{m}" '+('hidden' if m!='TR' else '')+'>'
 for label,key in [('Base','B_f'),('Modello J1','B_J'),('Storia F7','B_S'),('Catalogo C','B_C')]:
  chart+=f'<div class="bar"><span>{label}</span><div><i style="width:{r[key]/.26*100}%"></i></div><b>{r[key]:.5f}</b></div>'.replace(f'{r[key]:.5f}',f'{r[key]:.5f}'.replace('.',','))
 chart+='</div>'
chart+='<aside>Il Brier più basso indica l’errore minore. Le barre partono da zero e usano la stessa scala per tutte le aree.</aside></section>'
src=src.replace('<h2',chart+'<h2',1)
header="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · L04J1</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#15304a;background:#f4f6f7;font:17px/1.58 system-ui,sans-serif}
main{max-width:980px;background:white;margin:auto;padding:clamp(17px,5vw,62px)}header{display:flex;justify-content:space-between;font-size:13px;font-weight:650;letter-spacing:.04em;border-bottom:2px solid #148477;padding-bottom:14px;color:#07695e;gap:12px}
h1,h2,h3{line-height:1.13;text-wrap:balance;letter-spacing:-.03em}h1{font-size:clamp(32px,5.4vw,55px)}h2{border-top:1px solid #bdcdd2;padding-top:30px;margin-top:45px;font-size:clamp(24px,3vw,32px)}h3{font-size:26px;margin:10px 0 16px}
section{padding:clamp(14px,3vw,30px);margin-top:32px;background:#102e47;color:white;border-radius:12px}small{font-size:12px;color:#8ce0d4;font-weight:700;letter-spacing:.1em}aside{font-size:14px;color:#cfdee7;margin-top:16px}
button{color:white;background:transparent;border:1px solid #6f8998;border-radius:20px;padding:7px 21px;margin:0 6px 12px 0;cursor:pointer;font-weight:700}button[aria-pressed=true]{background:#9de4d1;color:#103244;border-color:transparent}.bar{display:grid;grid-template-columns:6em 1fr 4.7em;font-size:clamp(13px,1.9vw,16px);align-items:center;margin:10px 0;gap:7px;font-variant-numeric:tabular-nums}.bar div{background:#27435a}.bar i{display:block;height:13px;background:#9fbad0}.bar:last-child i{background:#70d9bf}.bar b{text-align:right}
.scroll{overflow:auto;margin:22px 0}table{width:100%;border-collapse:collapse;font-size:15px;font-variant-numeric:tabular-nums;white-space:nowrap}th,td{padding:10px 9px;border-bottom:1px solid #dfe7ea}th{background:#e8f4f0;color:#125b53}tbody tr:nth-child(even){background:#f6f9fa}a{color:#026d64}p:last-child{font-size:14px}
@media print{body{background:white;font-size:11pt}main{padding:0}section,table{break-inside:avoid}section{display:none}table{font-size:9pt}th,td{padding:5px}}
</style><main><header><span>PERSEO ETF &nbsp; / &nbsp; L04J1 + J1b</span><span>23 dicembre 2026</span></header>"""
footer="""</main><script>function choose(btn){document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));document.querySelectorAll('.area').forEach(d=>d.hidden=d.id!==btn.textContent)}</script></html>"""
Path('Perseo_L04J1.html').write_text(header+src+footer)
