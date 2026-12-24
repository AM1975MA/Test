from pathlib import Path
import pandas as pd,markdown2
from lxml import html
source=Path('p7/README.md').read_text()
body=markdown2.markdown(source,extras=['tables','header-ids'])
def graph(m):
    tr=pd.read_csv('priv7/tracks_'+m+'.csv');ch=pd.read_csv('p7/choices_'+m+'.csv').query("model=='Net'")
    z=tr.merge(ch,left_on=['date','name','lr'],right_on=['date','choice','lr']).groupby('epoch')[['train','validation']].mean()
    assert len(z)==24
    x=lambda i:61+(i-1)*542/23
    y=lambda v:22+(.27-v)*3100
    s='<svg role="img" aria-label="Brier di addestramento e validazione interna" viewBox="0 0 640 259">'
    for v in [.21,.22,.23,.24,.25,.26,.27]:
        s+=f'<path d="M61 {y(v)} H603" stroke="#d8e2e5"/><text x="50" y="{y(v)+4}" text-anchor="end">{v:.2f}</text>'
    for i in [1,4,8,12,16,20,24]:s+=f'<text x="{x(i)}" y="235" text-anchor="middle">{i}</text>'
    for k,color in [('train','#13746c'),('validation','#b24a1f')]:
        pts=' '.join(f'{x(i):.2f},{y(v):.2f}' for i,v in z[k].items())
        s+=f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="3.5"/>'
    return s+'<text x="330" y="254" text-anchor="middle">Epoca</text></svg>'
charts='<section><b>Le curve delle reti scelte</b><p><strong style="color:#13746c">● Addestramento</strong>　<strong style="color:#b24a1f">● Validazione interna</strong></p><small>Brier medio sui 34 rinnovi. Apri un’area per vedere le 24 epoche. Dopo lo stop la curva resta solo diagnostica. Il Brier di fit è mediato sui due semi, quello di validazione usa la previsione media.</small>'+''.join('<details '+('open' if m=='TR' else '')+'><summary>'+m+'</summary>'+graph(m)+'</details>' for m in ['TR','USA','EU'])+'</section>'
body=body.replace('<h3 ',charts+'<h3 ',1).replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
style="""*{box-sizing:border-box}html{background:#edf1f3;color:#193246;font:17px/1.57 system-ui,sans-serif}body{max-width:980px;margin:0 auto;background:white;padding:5vw 6vw}h1,h2,h3{line-height:1.18;letter-spacing:-.03em}h1{font-size:clamp(32px,5vw,51px);margin:18px 0 25px}h2{border-top:2px solid #19776f;padding-top:24px;margin-top:45px}h3{margin-top:32px}h1+p{font-size:1.13em;background:#e6f4f0;border-left:5px solid #19776f;padding:18px}h1+p+p,small{font-size:14px;color:#516779}a{color:#0a6b63}header{font-weight:bold;letter-spacing:.13em;font-size:13px;color:#19776f}.scroll{overflow-x:auto;margin:20px 0}table{width:100%;border-collapse:collapse;font-size:15px;line-height:1.34;font-variant-numeric:tabular-nums}td,th{padding:10px 9px;border-bottom:1px solid #dae3e7;white-space:nowrap}th{background:#173449;color:white;text-align:left}tr:nth-child(even){background:#f1f6f7}li{margin:12px 0}section{border:1px solid #c8d6dd;border-radius:10px;padding:18px;margin:24px 0}summary{cursor:pointer;margin-top:12px;font-weight:bold}svg{width:100%;display:block;font:14px system-ui;fill:#375269}code{white-space:normal;overflow-wrap:anywhere}@media(max-width:600px){html{font-size:16px}body{padding:21px 16px}td,th{font-size:14px;padding:8px}section{padding:10px}}@media print{body{padding:0}table{font-size:10px}td,th{padding:5px}.scroll,section{break-inside:avoid}h2,h3{break-after:avoid}}"""
output='<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · L04P7</title><style>'+style+'</style><body><header>PERSEO　/　L04　·　24 DIC 2026</header>'+body+'</body></html>'
doc=html.fromstring(output)
assert len(doc.xpath('//table'))==6 and len(doc.xpath('//svg'))==3
Path('Perseo_L04P7.html').write_text(output)
