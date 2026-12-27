from pathlib import Path
import pandas as pd,numpy as np,subprocess,re
B=Path('W13')
def render(p):
 s=subprocess.check_output(['pandoc',str(B/p),'-t','html5','--wrap=none'],text=True)
 s=re.sub('<colgroup>.*?</colgroup>','',s,flags=re.S)
 return s.replace('<table','<div class="scroll"><table').replace('</table>','</table></div>')
body=render('README.md')
a=pd.read_csv(B/'mesi.csv');p=a.query("area=='TR' and scenario=='base'").pivot(index='mese',columns='modello',values='logret')
c={'HE':('#087769','U109/F7 + E0013'),'HU':('#488bd2','U109/F7 + UNICA'),'RU':('#a35716','Ridge + UNICA'),'WF':('#574c68','Selettore fra quattro')}
v=np.vstack([np.ones(4),np.exp(p[list(c)].cumsum().values)])*10
top=np.ceil(v.max()/5)*5
x=lambda i:53+19*i
y=lambda z:218-185*z/top
svg='<figure><b>TR · Valore del conto in migliaia di euro</b><svg viewBox="0 0 730 255" role="img" aria-label="Conti mensili da diecimila euro, prima del filtro di liquidità">'
for j in np.arange(0,top+1,10):
 svg+=f'<path d="M53 {y(j)} H699" stroke="#d7dede"/><text x="20" y="{y(j)+5}">{int(j)}</text>'
for j,label in [(0,'gen 24'),(6,'lug 24'),(12,'gen 25'),(18,'lug 25'),(24,'gen 26'),(30,'lug 26'),(34,'nov 26')]:
 svg+=f'<text x="{x(j)}" y="243" text-anchor="middle">{label}</text>'
for j,(color,name) in enumerate(c.values()):
 pts=' '.join(f'{x(i)},{y(z):.1f}' for i,z in enumerate(v[:,j]))
 svg+=f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round" stroke-dasharray="{"6 4" if j==3 else "none"}"><title>{name}</title></polyline>'
svg+='</svg>'+''.join(f'<span style="color:{color}">● {label}</span>' for color,label in c.values())+'<figcaption>Prime coppie mensili senza filtro di liquidità. Ultima apertura di sola valutazione. Importi simulati.</figcaption></figure>'
body=body.replace('</table></div>','</table></div>'+svg,1)
css="""*{box-sizing:border-box}body{margin:0;color:#192f3e;background:#f4f6f5;font:17px/1.53 system-ui,sans-serif}main{max-width:1000px;margin:auto;background:white;padding:clamp(16px,5vw,64px)}h1,h2,h3{line-height:1.16;letter-spacing:-.03em}h1{font-size:clamp(30px,5vw,49px);margin:0;color:#0b3e48}h1+p,figcaption{color:#48656a;font-size:.88em}h2{font-size:1.53em;margin-top:2em;padding-top:1em;border-top:2px solid #22867c}strong{color:#085957}.scroll{overflow-x:auto;margin:22px 0}table{width:100%!important;border-collapse:collapse;white-space:nowrap;font-size:14px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px 10px;border-bottom:1px solid #dfe7e7}th{background:#124654;color:white}th:first-child,td:first-child{text-align:left}tr:nth-child(even){background:#f1f6f6}main>.scroll:first-of-type tbody tr:nth-child(5n+4){background:#d9f2e9;font-weight:650}main>.scroll:first-of-type tbody tr:nth-child(5n){border-bottom:2px solid #769e9e}figure{padding:18px;background:#f6faf9;margin:24px 0}svg{width:100%;display:block;font:14px system-ui;fill:#355364}span{display:inline-block;font-size:14px;font-weight:600;margin-right:15px}figcaption{margin-top:8px}summary{cursor:pointer;color:#006755;font-weight:bold}details{margin-top:32px}details td{white-space:normal}details h1{font-size:26px;margin-top:18px}pre{overflow:auto}li{margin:8px 0}@media print{body{font-size:11pt}main{padding:0}figure,table{break-inside:avoid}table{font-size:9pt}h2{break-after:avoid}}"""
Path('Perseo_W13.html').write_text('<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · W13 · Selezione e gestione</title><style>'+css+'</style><main>'+body+'<details><summary>Apri la verifica tecnica e le istruzioni di replica</summary>'+render('verifica.md')+'</details></main></html>')
