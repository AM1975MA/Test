"""Rapporto HTML statico e serie leggibili dei conti simulati. Richiede pandoc."""
from pathlib import Path
import numpy as np,pandas as pd,subprocess
B=Path('W09');R=Path('rebuild');out=Path('Perseo_W09.html')
html=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',str(B/'README.md')],text=True)
html=html.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
style="""body{margin:0;background:#f3f6fa;color:#19304a;font:16px/1.58 system-ui,sans-serif}
main{max-width:970px;margin:auto;background:white;padding:clamp(16px,4vw,48px)}
h1,h2{line-height:1.16;letter-spacing:-.03em;color:#103350}h1{font-size:clamp(30px,5vw,46px);margin:14px 0}
h2{margin-top:42px;border-top:2px solid #dfe7ef;padding-top:24px}h1+p{color:#53677e;font-size:14px}
h1+p+p{padding:16px;border-left:4px solid #08786e;background:#e8f7f4;font-size:1.08rem}
a,strong{color:#005d5a}a{text-underline-offset:3px}code{font-size:.9em;overflow-wrap:anywhere}
.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}
th,td{padding:10px 12px;border-bottom:1px solid #dce5eb;vertical-align:top;min-width:72px}td[style*="right"]{white-space:nowrap}th{background:#133754;color:white;text-align:left}tr:nth-child(even){background:#f2f6fa}
td:first-child{font-weight:620}nav{font-size:13px;font-weight:bold;letter-spacing:.14em;color:#007369}
@media(max-width:640px){td,th{font-size:13px;padding:8px;min-width:52px}td:first-child{min-width:65px}td:nth-child(3):last-child{min-width:105px}main{font-size:15px}}
@media print{body,main{background:white;padding:0;font-size:10pt}.scroll{overflow:visible}td,th{font-size:8pt;min-width:0;padding:5px}h2{break-after:avoid}tr{break-inside:avoid}th{background:white;color:#19304a}}"""
out.write_text('<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo ETF · W09</title><style>'+style+'</style><main><nav>PERSEO ETF &nbsp; / &nbsp; RICERCA &nbsp; / &nbsp; W09</nav>'+html+'</main></html>')
for tag in ['','storico_']:
 frames=[];curves=[]
 with np.load(B/(tag+'ordini.npz')) as orders, np.load(B/(tag+'nav.npz')) as nav:
    for label in orders.files:
        m,k,case=label.split('_',2)
        with np.load(R/('grid_'+m+'d2.npz')) as q:
            f=pd.DataFrame(orders[label]);days=pd.DatetimeIndex(q['dates'])
            f['data']=days[f.day];f['ticker']=q['tickers'][f.id]
            frames.append(f.assign(area=m,modello=k,scenario=case))
            curves.append(pd.DataFrame(dict(area=m,modello=k,scenario=case,data=days,patrimonio=nav[label])))
 for name,fs in [('movimenti',frames),('valori',curves)]:
    pd.concat(fs).to_csv(B/(tag+name+'.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
