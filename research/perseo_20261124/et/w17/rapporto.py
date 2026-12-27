"""Report autonomo. Eseguire dalla radice con pandoc, indicando il percorso HTML di uscita."""
import sys,subprocess,re,html
from pathlib import Path
import pandas as pd,numpy as np
B=Path('W17')
D=pd.read_csv(B/'conti.csv');C=pd.read_csv(B/'confronti.csv',dtype={'periodo':str})
BASE='https://github.com/AM1975MA/Test/blob/1744523e6e21306e2bac3c56b8475e2d4db225b1/research/perseo_20261124/et/w17/'
def n(x):
 return f'{x:.2f}'.replace('.',',').replace('-','−')
def label(x):
 return ('+' if x>0 else '')+n(x)
def card(m):
 tab=D[D.area==m].pivot(index='gruppo',columns='modello',values='CAGR')
 area={'TR':'Trade Republic','USA':'Stati Uniti','EU':'Europa'}[m]
 win=C[(C.area==m)&(C.confronto=='G-M')].set_index('periodo')
 a=win.loc['tot']
 out=f'<section id="{m}"><div class="top"><h2>{area}</h2><b>{int(a.positivi)}/30 vittorie</b></div><div class="nums">'
 for k,name in [('G','Graduale'),('L','Semplificata'),('M','Semestre')]:
    out+=f'<div>{name}<strong>{n(tab[k].median())}%</strong></div>'
 out+='</div><h3>Vantaggio della graduale sul benchmark</h3><div class="hint">Mediana in punti percentuali · vittorie a destra</div>'
 for q,txt in [('2024','2024'),('2025','2025'),('2026','2026¹')]:
    row=win.loc[q];x=row.mediana
    out+=f'<div class="bar"><span>{txt}</span><div class="rail"><i style="left:{50+min(x,0)}%;width:{abs(x)}%;background:{"#137465" if x>=0 else "#bd4f31"}"></i></div><b>{label(x)}</b><span>{int(row.positivi)}/30</span></div>'
 out+='<p class="hint">¹ Gennaio–ottobre. La barra parte da zero, al centro.</p>'
 out+=f'<details><summary>Confronta le 15 coppie di panieri</summary><p class="hint">CAGR per portafoglio. Ultima colonna in punti percentuali.</p><div class="scroll"><table><thead><tr><th>Metà</th><th>Grad.</th><th>Sempl.</th><th>Sem.</th><th>Grad. − Sem.</th></tr></thead><tbody>'
 for idx,row in tab.iterrows():
    val=row.G-row.M
    out+=f'<tr class="r{idx[-1]}"><td>{idx}</td><td>{n(row.G)}%</td><td>{n(row.L)}%</td><td>{n(row.M)}%</td><td class="{"pos" if val>0 else "neg"}">{label(val)}</td></tr>'
 return out+'</tbody></table></div></details></section>'
txt=(B/'README.md').read_text()
txt=txt[txt.index('## 1.'):]
txt=re.sub(r'\]\((?!https://)([^)]+)\)',lambda m:']('+BASE+m[1]+')',txt)
body=subprocess.run(['pandoc','-f','gfm','-t','html5','--wrap=none'],input=txt,text=True,capture_output=True,check=True).stdout
body=re.sub('<colgroup>.*?</colgroup>','',body,flags=re.S)
body=body.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
header="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · W17 · W11 e le famiglie di ETF</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f4;color:#142d39;font:16px/1.53 system-ui,sans-serif;font-variant-numeric:tabular-nums}main{max-width:1080px;margin:auto;padding:28px 4vw}header{background:#122f40;color:#eff8f5;padding:clamp(20px,4vw,48px);border-radius:16px}header b{font-size:.77rem;letter-spacing:.11em;color:#9be0ca}h1{font-size:clamp(26px,4vw,44px);line-height:1.13;letter-spacing:-.03em;max-width:760px;margin:18px 0}header p{max-width:760px}nav{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0}a{color:#006f66;text-underline-offset:3px}nav a{font-size:.85rem;font-weight:650}section,article{background:white;border:1px solid #dfe6e5;border-radius:14px;padding:clamp(14px,3vw,34px);margin:16px 0}h2{font-size:1.4rem;line-height:1.25}article h2:not(:first-child){border-top:1px solid #dde5e4;margin-top:30px;padding-top:26px}h3{font-size:1rem;margin:20px 0 2px}.top{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}.top b,.pos{color:#137465}.neg{color:#b43e23}.top h2{margin:0}.nums{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin:18px 0;gap:5px;font-size:clamp(11px,2vw,15px)}.nums>div{background:#eff6f4;border-radius:7px;padding:11px 5px;text-align:center}.nums strong{display:block;font-size:clamp(17px,3.8vw,32px)}.hint,footer{font-size:.86rem;color:#536671}.bar{display:grid;grid-template-columns:46px 1fr 57px 46px;gap:6px;align-items:center;margin-top:9px;font-size:.86rem}.bar :nth-last-child(-n+2){text-align:right}.rail{background:#edf1f3;position:relative;height:15px}.rail:after{content:'';position:absolute;left:50%;height:100%;border-left:1px solid #455b64}.rail i{position:absolute;height:100%}summary{cursor:pointer;color:#006f66;font-weight:600}.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:.88rem}td,th{padding:9px;text-align:right;border-bottom:1px solid #e8eded}td:first-child,th:first-child{text-align:left}th{background:#e8f0f3}td{min-width:78px}tr.rB td{border-bottom:2px solid #c1d3d9}article td,article th{min-width:115px}article a,code{overflow-wrap:anywhere}ul{padding-left:21px}li{margin:10px 0}footer{margin:20px 0}@media print{body{background:white;font-size:10pt}section,table{break-inside:avoid}nav,details{display:none}header{color:#122f40;background:white}main{padding:0}article{padding:5px;border:none}.scroll{overflow:visible}td,th,article td,article th{min-width:0;font-size:9pt}}
</style><main><header><b>PERSEO &nbsp; / &nbsp; W17 &nbsp; · &nbsp; 27 DIC 2026</b><h1>Quanto dipende W11 dagli ETF disponibili?</h1>
<p>Su TR la versione graduale batte i due migliori ETF del semestre in 23 panieri su 30. Contando da gennaio 2025, vince in 11 su 30. Il 79,25% annuo del catalogo completo resta un risultato storico fragile.</p></header>
<nav><a href="#TR">Trade Republic</a><a href="#USA">USA</a><a href="#EU">Europa</a><a href="#metodo">Metodo e verifiche</a></nav>
<p><b>CAGR mediano dopo i costi simulati</b> · Gennaio 2024 – ottobre 2026. Ogni area è stata divisa 15 volte in due metà senza famiglie comuni identificate. I 30 panieri condividono periodi e segnali. La verifica su ETF mai studiati e date future rimane aperta.</p>"""
page=header+''.join(card(m) for m in ['TR','USA','EU'])+'<article id="metodo">'+body+'</article><footer>Perseo ETF · Prova storica senza ordini reali · <a href="'+BASE+'README.md">Rapporto e dati su Test</a></footer></main></html>'
Path(sys.argv[1]).write_text(page)
