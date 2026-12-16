"""Render the signed-off report with Pandoc, no external assets."""
import subprocess
from pathlib import Path
import pandas as pd
def compare(here):
    data=pd.read_csv(here/'out/summary.csv')
    groups=['uniform','before','matched','favorite']
    titles=['Coppia libera','Estrazione anticipata','ETF simili','Favorito']
    html='<section class="chooser"><strong>Quante scimmie raggiungono Perseo?</strong><p>Su 1.000 percorsi, meno è meglio. Scegli il campione.</p>'
    for i,(tag,label) in enumerate([('common','51 mesi'),('strict','30 rigorosi'),('legacy','28 originari')]):
        html+=f'<input type="radio" name="mode" id="r{i}" '+('checked' if i==0 else '')+f'><label for="r{i}">{label}</label>'
    for i,tag in enumerate(['common','strict','legacy']):
        tab=data[data['sample']==tag].set_index(['test','market'])
        html+=f'<div class="grid g{i}"><span></span><b>USA</b><b>EU</b><b>TR</b>'
        for title,group in zip(titles,groups):
            html+=f'<span>{title}</span>'
            for m in ['USA','EU','TR']:
                n=int(tab.loc[(group,m),'at_least'])
                html+=f'<b class="cell" style="--pct:{n/10}%">{n}</b>'
        html+='</div>'
    return html+'<small>Le prime tre righe misurano la scelta di coppia. L’ultima misura la preferenza fra i due titolari. Le date effettive variano quando mancano quotazioni.</small></section>'
here=Path(__file__).parent
doc=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',str(here/'README.md')],text=True)
doc=doc.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
doc=doc.replace('<h2 ', '<h2 ').replace('<h1', '<header><div>PERSEO &nbsp; / &nbsp; LABORATORIO ETF</div><h1',1).replace('</p>','</p></header>',1)
style="""*{box-sizing:border-box}body{margin:0 auto;background:#f1f5f6;color:#172e3b;font:17px/1.58 system-ui,sans-serif}main{max-width:880px;background:white;margin:auto;padding:0 6% 44px;padding-inline:clamp(16px,5vw,56px)}header{color:#fff;background:#12384b;padding:35px clamp(16px,5vw,56px) 25px;margin:0 calc(-1 * clamp(16px,5vw,56px)) 26px;border-bottom:5px solid #34b99b}header div{font-weight:750;color:#83e5cf;font-size:12px;letter-spacing:2px}h1{font-size:clamp(30px,5vw,46px);margin:14px 0;letter-spacing:-.03em;line-height:1.13}header p{font-size:14px;color:#ceebe9;margin:0}header+p{font-size:1.11em;color:#103c47}h2{font-size:1.43em;letter-spacing:-.025em;line-height:1.23;border-top:1px solid #d6e1e3;padding-top:24px;margin-top:30px;color:#115e60}a{color:#006d71;text-underline-offset:3px}p{overflow-wrap:anywhere}.scroll{overflow-x:auto;margin:18px 0}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:15px}th,td{padding:10px 8px;border-bottom:1px solid #d4e4e6}th{background:#163e4f;color:white}tbody tr:nth-child(even){background:#f0f7f7}tbody tr:last-child{background:#deeee9}pre{overflow:auto;background:#e8f3f5;padding:12px;font-size:14px}main>p:last-child{font-size:13px;color:#516b76}@media(max-width:540px){body{font-size:15px}table{font-size:12px;line-height:1.35}td,th{padding:8px 4px}td{overflow-wrap:normal}h2{font-size:21px}}@media print{body{font-size:10pt}main{max-width:none;padding:0}header{margin:0;padding:16px}table{font-size:10pt}.scroll{break-inside:avoid}h2{break-after:avoid}}"""
style+=""".chooser{background:#edf5f5;padding:16px;border-radius:8px;margin:20px auto;color:#15394a}.chooser p,.chooser small{font-size:.84em}.chooser label{font-size:.81em;display:inline-block;padding:6px 9px;margin:0 3px 8px 0;background:#fff;cursor:pointer;border:1px solid #bccecf;border-radius:4px}.chooser input{position:absolute;opacity:0}.chooser input:focus-visible+label{outline:2px solid #ba5f33}.chooser input:checked+label{background:#144c56;color:white}.grid{display:none;grid-template-columns:1.9fr repeat(3,1fr);gap:5px;margin:8px 0 12px;align-items:center;font-size:.86em}.grid b{text-align:center}.cell{background:linear-gradient(to right,#f7c8a9 var(--pct),#fff var(--pct));padding:5px;border-radius:3px}#r0:checked~.g0,#r1:checked~.g1,#r2:checked~.g2{display:grid}@media(max-width:540px){.chooser{padding:10px}.chooser label{font-size:12px;padding:5px}.grid{font-size:12px}th,td{font-variant-numeric:tabular-nums}}"""
anchor='<h2 id="quanto-conta-la-difficoltà-del-confronto">'
assert anchor in doc
doc=doc.replace(anchor,compare(here)+anchor)
html='<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET63</title><style>'+style+'</style><main>'+doc+'</main></html>'
(here/'Perseo_ET63_Mille_scimmie.html').write_text(html)
