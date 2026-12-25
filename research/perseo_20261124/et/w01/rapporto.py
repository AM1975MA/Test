from pathlib import Path
import numpy as np,pandas as pd,re,html
R=Path('W01')
def f(x):return f'{x:.2f}'.replace('.',',').replace('-','−')
def tab(rows):
 def row(r,k):return '<tr>'+''.join('<'+k+'>'+str(t)+'</'+k+'>' for t in r)+'</tr>'
 return '<div class="scroll"><table>'+row(rows[0],'th')+''.join(row(r,'td') for r in rows[1:])+'</table></div>'
def grafico():
 d=pd.read_csv(R/'serie.csv').query("area=='TR' and scenario=='base'")
 svg='<svg role="img" aria-label="Capitale mensile di quattro conti simulati a partire da diecimila euro" viewBox="0 0 760 322" xmlns="http://www.w3.org/2000/svg">'
 for v in [0,1,2,3,4,5,6,7,8]:
  y=284-v*33
  svg+=f'<path d="M47 {y}h678" stroke="#d4e0e5"/><text x="38" y="{y+4}" text-anchor="end">{10*v}k</text>'
 for j in range(7):
  svg+=f'<text x="{47+678*j*12/82}" y="309">{2020+j}</text>'
 for t,u,c in [('C','UNICA','#487594'),('A','UNICA','#a49784'),('C','U-A','#037561'),('A','U-A','#cf5b22')]:
  r=d.query("ramo==@t and modello==@u").iloc[0,4:].values.astype(float)
  a=np.exp(np.r_[0,r.cumsum()]);pts=' '.join(f'{47+678*j/82:.2f},{284-x*33:.2f}' for j,x in enumerate(a))
  svg+=f'<polyline points="{pts}" stroke="{c}" fill="none" stroke-width="{2.7 if u=="U-A" else 1.8}"/>'
 return svg+'</svg>'
s="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · W01 | U-A su tre mercati</title>
<style>*{box-sizing:border-box}body{margin:0 auto;max-width:980px;color:#172e3b;font:16px/1.53 system-ui;background:#f4f6f5}main{background:white;padding:clamp(16px,4vw,48px)}header{color:white;background:#123744;padding:clamp(22px,5vw,52px)}h1{font-size:clamp(30px,5vw,48px);line-height:1.13;letter-spacing:-.04em;margin:20px 0}header p{font-size:18px;color:#daeee6;margin:0}small{font-size:12px;letter-spacing:.11em;font-weight:700;color:#9be2ca}h2{font-size:23px;line-height:1.24;margin-top:34px;border-top:1px solid #d6e0e2;padding-top:20px;letter-spacing:-.025em}table{border-collapse:collapse;font-size:14px;min-width:100%;font-variant-numeric:tabular-nums}th,td{text-align:right;white-space:nowrap;padding:9px 10px;border-bottom:1px solid #dfe6e9}th{background:#e2eeec}th:first-child,td:first-child{text-align:left}tr:nth-child(even){background:#f6f9fa}.scroll{overflow:auto}svg{width:100%;font-size:13px;fill:#526970}aside{background:#f1f7f5;border-left:4px solid #047565;padding:15px;margin-top:16px}a{color:#006953}summary{cursor:pointer;font-weight:700}details{margin-top:22px;padding:14px;background:#f5f7f7}.key{display:flex;flex-wrap:wrap;gap:12px;font-size:14px}.key b:before{content:'━ ';font-size:19px}article{font-size:14px} @media print{body{font-size:11pt}details>*,details{display:block!important}table,svg,h2{break-inside:avoid}h2{break-after:avoid}.scroll{overflow:visible}th,td{font-size:9pt;padding:5px}}</style>
<header><small>PERSEO &nbsp; / &nbsp; W01 &nbsp; · &nbsp; 25 DIC 2026</small><h1>Quanto del 33% si può ripetere?</h1><p>Il conto storico torna al centesimo. La selezione autonoma cambia entrambi gli ETF in 65 mesi su 82 e chiude al 10,32% annuo. Nessuno dei due risultati offre una previsione affidabile.</p></header><main>
<b>TR &nbsp;·&nbsp; Capitale simulato in euro</b><div class="key"><b style="color:#037561">U-A storico</b><b style="color:#487594">UNICA storico</b><b style="color:#cf5b22">U-A autonomo</b><b style="color:#796c5c">UNICA autonomo</b></div>"""+grafico()+"""
<article>Alla prima apertura di ciascun mese, da gennaio 2020 a novembre 2026. La linea arancione è ancora sotto 10.000 € alla fine del 2025. I dieci mesi successivi rendono il 106,01%.</article>
<h2>Lo stop adattivo vale 9,50 punti annui in più?</h2>
<p>A selezione storica invariata U-A passa dal 23,49% di UNICA al 33,00%. La tabella mostra come cambia il test al crescere del numero di strategie confrontate. La soglia usata è 0,05.</p>"""
s+=tab([['Confronti su TR storico','p contro zero','p contro UNICA'],['Solo U-A · Wolfram','0,0196','0,0361'],['5 modelli · Wolfram','0,0269','0,0734'],['5 modelli · Python','0,0266','0,0753'],['21 modelli · Python','0,0333','0,1349'],['21 × 3 aree × 2 selezioni · Python','0,1369','0,5600']])
s+='<aside><b>Lettura pratica</b><br>Il rendimento storico appare positivo nel confronto locale. Il vantaggio dello stop perde significatività già con cinque modelli. Tre mesi spiegano l’80,5% del suo vantaggio logaritmico.</aside><h2>TR con 10.000 € iniziali</h2><p>C usa le priorità storiche U109 e 23 revisioni aggiuntive. A ricostruisce le scelte mensili con un altro metodo. I risultati includono i costi simulati ed escludono le imposte. DD indica il massimo calo fra aperture.</p>'
d=pd.read_csv(R/'conti.csv').query("area=='TR' and modello=='U-A'")
rows=[['Scenario','C · CAGR','C · DD','A · CAGR','A · DD']]
for sc,l in [('base','Base'),('caro','30 pb per lato'),('ritardo','Ritardo di una seduta'),('insieme','Costi e stop doppi + ritardo')]:
 rows.append([l]+[f(v)+'%' for v in d.query('scenario==@sc')[['CAGR','DD']].values.flatten()])
s+=tab(rows)+'<p>In 47 ripartenze triennali su mesi sovrapposti, la selezione storica chiude sempre sopra il capitale iniziale. La selezione autonoma perde in 31 casi, con un CAGR mediano del −1,84%.</p><h2>Confronto fra i cinque modelli</h2><p>CAGR in percentuale. Ultime due colonne dedicate a U-A. Gli USA usano dollari e gli altri mercati euro.</p>'
lines=(R/'README.md').read_text().splitlines()
table=[[a.strip() for a in l.strip('|').split('|')] for l in lines if l.startswith('|') and '---' not in l]
table[0][-1]='Stress U-A'
s+=tab(table)
s+='<h2>Verifica indipendente con Wolfram</h2><p>20.000 ricampionamenti a blocchi di sei mesi per area e selezione. Gli intervalli al 95% si riferiscono al CAGR storico delle serie fissate. I p-value qui sotto sono singoli e unilaterali.</p>'
rows=[['Serie','CAGR U-A','Intervallo storico','p contro zero','p contro UNICA']]
for a in pd.read_csv(R/'Wolfram.csv').itertuples():
 rows.append([a.serie[:-1]+' '+a.serie[-1],f(a.UA)+'%',f(a.lo)+'% / '+f(a.hi)+'%',('<0,0001' if a.p0<.0001 else ('%.4f'%a.p0).replace('.',',')),('%.4f'%a.pD).replace('.',',')])
s+=tab(rows)+'<aside><b>Decisione</b><br>Conservare UNICA come riferimento. Prima di attribuire un rendimento atteso a U-A, rigenerare le decisioni U109 con gli input disponibili a ogni data e misurare sul broker i prezzi per le quantità richieste.</aside>'
for l in lines:
 if l.startswith('## '):
  if '1.' not in l:s+='</details>'
  s+='<details><summary>'+l[3:]+'</summary>'
 elif l and not l.startswith(('#','|','25 dicembre','**Decisione')):
  s+='<p>'+re.sub(r'\[(.*?)\]\((.*?)\)',r'<a href="\2">\1</a>',html.escape(l))+'</p>'
s+='</details></main></html>'
Path('Perseo_W01.html').write_text(s)
