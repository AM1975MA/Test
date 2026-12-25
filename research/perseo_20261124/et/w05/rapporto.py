from pathlib import Path
import numpy as np,pandas as pd,html,re
P=Path('W05')
def inline(s):
 s=html.escape(s)
 s=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',s)
 return re.sub(r'\[(.*?)\]\((https://[^)]+)\)',r'<a href="\2">\1</a>',s)
def tab(s,main):
 rows=[[x.strip() for x in l.strip('|').split('|')] for l in s.splitlines()]
 z='<div class="scroll"><table class="'+('top' if main else '')+'">'
 for i,r in enumerate(rows):
  if i==1:continue
  t='th' if i==0 else 'td'
  z+='<tr>'+''.join(f'<{t} data-label="{inline(rows[0][j])}">{inline(x)}</{t}>' for j,x in enumerate(r))+'</tr>'
 return z+'</table></div>'
def chart():
 y=np.load(P/'TR/0/percorsi.npz')
 vals=y['nav'][[list(y['codici']).index(k) for k in ['R','D3']]]
 d=pd.DatetimeIndex(np.load(P/'calendario_TR.npy')); assert len(d)==vals.shape[1]
 x=np.linspace(65,832,len(d))
 z='<figure><figcaption>Perdita dal massimo precedente su TR</figcaption><div class="legend"><span>━━ UNICA attuale</span><strong>━━ W05.3 · Volatilità</strong></div><svg viewBox="0 0 850 232" role="img" aria-label="Nel luglio 2026 la perdita raggiunge il 31,06 per cento con UNICA e il 19,53 per cento con W05.3">'
 for p in (0,10,20,30):
  b=18+p*5.45
  z+=f'<path d="M65 {b}H832" stroke="#d7dfdf"/><text x="54" text-anchor="end" y="{b+5}">{-p}%</text>'
 for year in range(2022,2027):
  xx=x[(d.year==year).argmax()]
  z+=f'<text x="{xx}" y="222">{year}</text>'
 for v,color in zip(vals,['#b75d35','#007567']):
  draw=1-v/np.maximum.accumulate(v);a=18+draw*545
  pts=' '.join(f'{u:.1f},{b:.1f}' for u,b in zip(x,a))
  j=draw.argmax()
  z+=f'<polyline points="{pts}" stroke="{color}" fill="none" stroke-width="1.85"/><circle fill="{color}" cx="{x[j]}" cy="{a[j]}" r="5"/>'
 return z+'</svg></figure>'
out="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo W05 · Quanto investire nei due ETF?</title><style>
*{box-sizing:border-box}body{max-width:950px;margin:0 auto;background:#f7f8f6;padding:32px 18px;font:17px/1.53 system-ui,sans-serif;color:#142f3e}header{color:#006f5e;font-size:13px;font-weight:720;letter-spacing:2px}h1{font-size:clamp(32px,5vw,47px);line-height:1.04;letter-spacing:-.04em;margin:.4em 0}strong,a{color:#006552}body>p:first-of-type,footer{font-size:.87em}p{max-width:89ch}figure{padding:16px;margin:22px 0;background:white;border-radius:10px}figcaption{font-size:1.12em;font-weight:670}text{fill:#4f6269;font-size:15px}.legend{display:flex;flex-wrap:wrap;gap:14px;font-size:14px;color:#a8502e;margin:8px 0}details{border-top:1px solid #becdce}summary{cursor:pointer;font-weight:700;font-size:1.08em;padding:15px 0}button{background:#e2eee9;border:0;border-radius:6px;color:#005a50;font:inherit;font-weight:650;font-size:.86em;padding:9px 14px;cursor:pointer;margin:8px 0 15px}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;background:white;font-size:.91em}td,th{padding:10px;text-align:right;border-bottom:1px solid #dfe7e5}td:first-child,th:first-child{text-align:left}td+td{white-space:nowrap}th{background:#193442;color:white}.top tr:nth-child(3){background:#d7eee4;font-weight:700}footer{margin-top:30px}
@media(max-width:620px){body{font-size:16px}td,th{padding:7px}.top,.top tr,.top td{display:block}.top tr:first-child{display:none}.top td:first-child{font-weight:700;background:#193442;color:white}.top td+td:before{content:attr(data-label);float:left;color:#44616d}.top td{padding:5px 10px}figure{padding:8px;margin:12px -8px}text{font-size:19px}}
@media print{body{font-size:10pt;padding:0}.scroll{overflow:visible}figure,tr,summary{break-inside:avoid}button{display:none}summary{break-after:avoid}}
</style><body><header>PERSEO &nbsp; / &nbsp; ETF &nbsp; · &nbsp; W05</header>"""
i=0
for s in (P/'README.md').read_text().strip().split('\n\n'):
 if s.startswith('# '):out+='<h1>'+inline(s.split(' · ',1)[1])+'</h1>'
 elif s.startswith('## '):
  out+=('</details>' if i else '<button onclick="toggleAll()">Apri o chiudi tutti gli approfondimenti</button>')+'<details><summary>'+inline(s[3:])+'</summary>';i+=1
 elif s.startswith('|'):out+=tab(s,i==0)+(chart() if not i else '')
 elif not s.startswith('[Dettagli della replica'):out+='<p>'+inline(s)+'</p>'
out+='''</details><footer>Nel pacchetto privato sono inclusi i risultati per area, i percorsi giornalieri, le scelte mensili, gli ordini principali e le istruzioni per la replica.</footer><script>function toggleAll(force){const a=[...document.querySelectorAll("details")],v=force||a.some(d=>!d.open);a.forEach(d=>d.open=v)}window.onbeforeprint=()=>toggleAll(true)</script></body></html>'''
assert i==6 and out.count('<table')==6 and '25.759' in out
Path('Perseo_W05.html').write_text(out)