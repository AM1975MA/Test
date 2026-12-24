from pathlib import Path
import markdown2
p=Path('p16')
body=markdown2.markdown((p/'README.md').read_text(),extras=['tables'])
assert body.count('<table>')==5
body=body.replace('<table>','<div><table>').replace('</table>','</table></div>')
html="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · L04P16</title>
<style>body{margin:0;background:#f3f6f7;color:#162e3e;font:17px/1.53 system-ui}main{max-width:900px;margin:auto;padding:5vw;background:white}header{font-weight:750;color:#006e65;letter-spacing:2px;font-size:13px;border-top:5px solid;padding-top:16px}h1{font-size:clamp(34px,5vw,54px);line-height:1.07;letter-spacing:-.04em}h2{border-top:1px solid #bbcfce;padding-top:22px;margin-top:45px;line-height:1.2}p:first-of-type{background:#e8f5f1;padding:20px;border-left:4px solid #08786d}a,strong,h3{color:#00665f}div{overflow:auto}table{border-collapse:collapse;width:100%;font-size:15px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:10px;border-bottom:1px solid #dfe6e9}th{text-align:right;background:#17384b;color:white}td:first-child,th:first-child{text-align:left}tr:nth-child(even){background:#f3f7f8}tr{break-inside:avoid}@media print{main{padding:0}body,table{font-size:11pt}h2,h3{break-after:avoid}div{overflow:visible}}</style><main><header>PERSEO ETF &nbsp; / &nbsp; L04P16</header>"""+body+"</main></html>"
Path('/mnt/data/Perseo_L04P16.html').write_text(html)
