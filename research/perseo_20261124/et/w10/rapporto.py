from pathlib import Path
import numpy as np,pandas as pd, subprocess,sys
B=Path('W10')
def chart(s):
 z=np.load(B/'TR_nav.npz');x=pd.read_csv(B/'TR_conti.csv');x=x[x.scenario==s].set_index('modello')
 dates=pd.DatetimeIndex(np.load('conto_TR/assi.npz')['dates'])
 dates=dates[dates>='2024-01-01']
 out='<svg role="img" aria-label="Patrimonio giornaliero simulato su TR, in euro" viewBox="0 0 774 322">'
 def xof(t):return 65+(t-dates[0]).days/(dates[-1]-dates[0]).days*675
 def yof(v):return 283-v/80000*260
 for t in range(0,80001,10000):
    y=yof(t);out+=f'<path d="M65 {y}h675" stroke="#d6e1de"/><text x="54" y="{y+5}" text-anchor="end">{t//1000} mila</text>'
 for dt,label in [('2024-01-02','gen 24'),('2024-07-01','lug 24'),('2025-01-02','gen 25'),('2025-07-01','lug 25'),('2026-01-02','gen 26'),('2026-11-02','nov 26')]:
    out+=f'<text x="{xof(pd.Timestamp(dt))}" y="309" text-anchor="middle">{label}</text>'
 leg=''
 for k,name,color in [('H_E0414','E0414','#b55017'),('H_S11','S11','#7153a5'),('R10_UNICA','Ridge + UNICA','#285987'),('Esteso','Esteso','#00826e')]:
    v=z[k+'_'+s];assert len(v)==len(dates) and v.max()<=80000
    pts=' '.join(f'{xof(t):.2f},{yof(val):.2f}' for t,val in zip(dates,v))
    out+=f'<polyline stroke="{color}" stroke-width="2.2" fill="none" points="{pts}"><title>{name}</title></polyline>'
    val=f'{v[-1]:,.0f}'.replace(',','.')
    leg+=f'<span style="color:{color}">{name} <b>{val} €</b></span>'
 return '<div class="legend">'+leg+'</div>'+out+'</svg>'
def md(file):return subprocess.check_output(['pandoc',str(B/file),'-f','gfm','-t','html5','--wrap=none'],text=True)
main=md('README.md')
parts=main.split('<h2',1)
body=parts[0]+'<section><b>Patrimonio giornaliero TR in euro</b><p>Apri uno scenario per confrontare le curve. La scala rimane identica.</p>'
for s,label in [('base','Base'),('ritardo1','Ritardo di una seduta'),('volume1','Solo limite sugli acquisti'),('combinato','Stress combinato')]:
 body+='<details'+(' open' if s=='base' else '')+'><summary>'+label+'</summary>'+chart(s)+'</details>'
body+='</section><h2'+parts[1]
for f,title in [('universi.md','Universi e ammissioni'),('conto.md','Contabilità ed esecuzione'),('revisione.md','Revisione indipendente dei calcoli')]:
 body+='<details><summary>'+title+'</summary>'+md(f)+'</details>'
body=body.replace('<table','<div class="scroll"><table').replace('</table>','</table></div>')
html="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · W10</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f5f4;color:#1b3341;font:17px/1.57 system-ui,sans-serif}
main{max-width:990px;margin:auto;background:white;padding:clamp(18px,5vw,60px)}header{color:#087363;font-size:13px;font-weight:750;letter-spacing:2px;border-top:5px solid #087363;padding-top:17px}
h1,h2{line-height:1.16;letter-spacing:-.03em}h1{font-size:clamp(32px,5.7vw,53px);margin:19px 0}h1+p{font-size:15px;color:#516674}h2{font-size:27px;margin-top:45px}a{color:#006956}section{padding:18px;background:#f4f8f6;margin:22px 0}section p{font-size:14px;margin:6px 0 16px}.scroll{overflow-x:auto;margin:22px 0}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:15px}th,td{padding:10px 12px;border-bottom:1px solid #d6e1de}td:not(:first-child){white-space:nowrap}th{background:#1b3341;color:white;font-size:13px}tr:nth-child(even){background:#f2f7f6}
details{margin:8px 0;border:1px solid #cfddd8;background:white;padding:10px 14px}summary{cursor:pointer;color:#086956;font-weight:bold}svg{width:100%;height:auto}text{fill:#4a6271;font-size:14px}.legend{display:flex;flex-wrap:wrap;gap:7px 19px;font-size:14px;padding-top:14px}code{overflow-wrap:anywhere}pre{white-space:pre-wrap}
@media(max-width:600px){body{font-size:16px}section{padding:10px}details{padding:8px}td,th{padding:7px}h2{font-size:23px}}@media print{body{font-size:11pt}main{padding:0}section,table,tr{break-inside:avoid}h2{break-after:avoid}}
</style><main><header>PERSEO &nbsp; / &nbsp; ETF &nbsp; / &nbsp; W10</header>"""+body+"</main></html>"
Path(sys.argv[1] if len(sys.argv)>1 else 'Perseo_W10.html').write_text(html)
