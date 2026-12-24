from pathlib import Path
import markdown2,re,html
md=Path("p8/README.md").read_text()
a=markdown2.markdown(md,extras=['tables'])
a=a.replace('<table>', '<div class="table"><table>').replace('</table>', '</table></div>')
style="""*{box-sizing:border-box}body{margin:0 auto;font:17px/1.53 system-ui,sans-serif;color:#142e42;background:#f4f6f7}main{max-width:970px;margin:auto;background:#fff;padding:clamp(18px,5vw,55px)}header{color:#006960;letter-spacing:.11em;font-size:13px;font-weight:700;border-bottom:1px solid #afc8c8;padding-bottom:12px}h1,h2,h3{line-height:1.16;letter-spacing:-.03em}h1{font-size:clamp(32px,5vw,50px)}h2{font-size:27px;border-top:1px solid #c5d6db;padding-top:24px;margin-top:35px}h3{font-size:22px}a{color:#00675e}p,li{max-width:84ch}li{margin-bottom:10px}.table{overflow-x:auto;margin:22px 0}table{border-collapse:collapse;font-size:15px;width:100%;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:9px 10px;border-bottom:1px solid #dfe7ed}th{background:#173449;color:white;font-size:14px}tbody tr:nth-child(even){background:#f2f6f7}td:not(:first-child){white-space:nowrap}section{margin:22px 0;background:#f2f6f7;padding:18px}section b{font-size:15px}section div{margin:8px 0;display:grid;grid-template-columns:74px 1fr 60px;align-items:center;font-size:14px;gap:8px}i{background:#e2e8eb}em{display:block;height:13px}small{color:#45606e}code{overflow-wrap:anywhere}@media print{body{font-size:11pt}main{padding:0}table{font-size:9pt}th{color:#132839}tr,section{break-inside:avoid}h2,h3{break-after:avoid}}"""
bar='<section><b>Estremi riconosciuti con il segno corretto</b><br><small>Catalogo TR · percentuale per classe reale</small>'
for name,v,color in [('Ribassi',7.34,'#af461e'),('Rialzi',49.29,'#08776e')]:
    bar+=f'<div><span>{name}</span><i><em style="background:{color};width:{v}%"></em></i><strong>{str(v).replace(".",",")}%</strong></div>'
bar+='</section>'
a=a.replace('</p>','</p>'+bar,1)
Path('Perseo_L04P8.html').write_text('<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · L04P8</title><style>'+style+'</style><main><header>PERSEO ETF &nbsp; / &nbsp; RICERCA L04 &nbsp; / &nbsp; 24 DIC 2026</header>'+a+'</main></html>')
