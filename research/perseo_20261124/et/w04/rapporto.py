from pathlib import Path
import numpy as np,pandas as pd,html,re
R=Path('W04')
def inline(s):
 s=html.escape(s)
 s=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',s)
 return re.sub(r'\[(.*?)\]\((https://[^)]+)\)',r'<a href="\2">\1</a>',s)
def table(rows):
 return '<div class="scroll"><table>'+''.join('<tr>'+''.join('<%s>%s</%s>'%(k,inline(str(x)),k) for x in l)+'</tr>' for i,l in enumerate(rows) for k in ['td' if i else 'th'])+'</table></div>'
page="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · Quanto conta il secondo ETF?</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;background:#f5f6f3;color:#193442;font:17px/1.53 system-ui,sans-serif;max-width:895px;padding:4vw 18px 8vh}header{color:#006757;letter-spacing:.13em;font-weight:700;font-size:.81em}h1{font-size:clamp(31px,5vw,47px);line-height:1.04;letter-spacing:-.04em;margin:.42em 0}p:first-of-type{font-size:.84em}a,strong{color:#006451}details{border-top:1px solid #bfd4cf}summary{cursor:pointer;font-weight:700;padding:15px 0}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;background:white;font-size:.91em}td,th{padding:11px;text-align:right;border-bottom:1px solid #dfe7e5}td:first-child,th:first-child{text-align:left}th{background:#193442;color:white}body>.scroll tr:nth-child(n+3){background:#e2f2eb}body>.scroll+p{border-left:4px solid #008775;padding-left:14px}small{color:#47626b}body>p:nth-last-of-type(1){margin-bottom:28px}@media(max-width:600px){body{font-size:16px}td,th{padding:7px}body>.scroll table,body>.scroll tr,body>.scroll td{display:block}body>.scroll tr:first-child{display:none}body>.scroll td:first-child{font-weight:700;background:#193442;color:white}body>.scroll td+td:before{content:attr(data-label);float:left;color:#44616d}body>.scroll td+td{font-variant-numeric:tabular-nums}body>.scroll td{padding:6px 10px}}@media print{body{font-size:11pt;padding:0}.scroll{overflow:visible}tr,summary{break-inside:avoid}}
</style><body><header>PERSEO &nbsp; / &nbsp; ETF &nbsp; · &nbsp; W04</header><h1>Quanto conta il secondo ETF?</h1>"""
n=0
for s in (R/'README.md').read_text().strip().split('\n\n'):
 if s.startswith('# '):continue
 if s.startswith('## '):
  page+=('</details>' if n else '')+'<details><summary>'+inline(s[3:])+'</summary>'
  n+=1
 elif s.startswith('|'):
  rows=[[c.strip() for c in r.strip('|').split('|')] for r in s.splitlines()]
  t=table([rows[0]]+rows[2:])
  if not n:
   i=iter(rows[0]*(len(rows)-2))
   t=re.sub('<td>',lambda m:'<td data-label="'+html.escape(next(i))+'">',t)
  page+=t
 else:page+='<p>'+inline(s)+'</p>'
page+='''</details><p><small>Simulazione storica su dati Xetra. Costi ipotizzati, imposte escluse. Mancano gli eseguiti di Trade Republic.</small></p><script>window.onbeforeprint=()=>document.querySelectorAll("details").forEach(d=>d.open=true)</script></body></html>'''
assert n==3 and '139,16' in page and page.count('<table>')==4
Path('Perseo_W04.html').write_text(page)
