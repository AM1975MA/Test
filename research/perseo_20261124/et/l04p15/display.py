from pathlib import Path
import pandas as pd,markdown2
from lxml import html
s=markdown2.markdown(Path('p15/README.md').read_text(),extras=['tables','header-ids'])
dates=pd.read_csv('p15/day5.csv').query("area=='TR' and scope=='A2'")
b='<section><b>Le 17 date confrontabili su TR A2</b><p>Differenza media in punti di rendimento orientato, dall’apertura 6 alla chiusura 20. A destra prevalgono le conferme, a sinistra le smentite.</p>'
for _,d in dates.iterrows():
 v=100*d.difference;w=abs(v)*3.75;x=50-w if v<0 else 50
 b+=f'<div class="row"><span>{d.date}</span><div class="scale"><i style="left:{x}%;width:{w}%;background:{"#bc5423" if v<0 else "#12756e"}"></i></div><b>{v:+.2f}</b></div>'.replace(f'{v:+.2f}',f'{v:+.2f}'.replace('.',','))
b+='</section>'
s=s.replace('<p>TR A2 è positivo',b+'<p>TR A2 è positivo').replace('<table>','<div class="tabs"><table>').replace('</table>','</table></div>')
css="""*{box-sizing:border-box}html{background:#edf1f3;color:#193246;font:17px/1.57 system-ui,sans-serif}body{max-width:970px;margin:0 auto;background:white;padding:5vw min(6vw,65px)}h1,h2,h3{line-height:1.16;letter-spacing:-.03em}h1{font-size:clamp(34px,5vw,53px);margin:18px 0 25px}h2{border-top:2px solid #19776f;padding-top:24px;margin-top:45px}h3{margin-top:32px}h1+p{font-size:1.13em;background:#e6f4f0;border-left:5px solid #19776f;padding:18px}h1+p+p{font-size:14px;color:#516779}a{color:#0a6b63}header{font-weight:bold;letter-spacing:.13em;font-size:13px;color:#19776f}.tabs{overflow-x:auto;margin:20px 0}table{width:100%;border-collapse:collapse;font-size:15px;line-height:1.34;font-variant-numeric:tabular-nums}td,th{padding:10px 9px;border-bottom:1px solid #dae3e7;min-width:100px}th{background:#173449;color:white;text-align:left}tr:nth-child(even){background:#f1f6f7}li{margin:12px 0}section{border:1px solid #c8d6dd;border-radius:10px;padding:18px;margin:24px 0}section p{font-size:14px}.row{display:grid;grid-template-columns:6.5em 1fr 4em;align-items:center;font-size:14px;font-variant-numeric:tabular-nums}.row b{text-align:right}.scale{height:24px;background:linear-gradient(to right,#f5f7f8 49.8%,#8195a3 49.8% 50.2%,#f5f7f8 50.2%);position:relative}i{height:60%;top:20%;position:absolute}code{overflow-wrap:anywhere}@media(max-width:600px){html{font-size:16px}body{padding:21px 16px}td,th{font-size:14px;padding:8px}section{padding:10px}.row{font-size:12px}}@media print{body{padding:0}table{font-size:10px}td,th{padding:5px}.tabs,section{break-inside:avoid}h2,h3{break-after:avoid}}"""
o='<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · L04P15</title><style>'+css+'</style><body><header>PERSEO　/　L04　·　24 DIC 2026</header>'+s+'</body></html>'
d=html.fromstring(o);assert len(d.xpath('//table'))==7 and len(d.xpath('//i'))==17
Path('Perseo_L04P15.html').write_text(o)
