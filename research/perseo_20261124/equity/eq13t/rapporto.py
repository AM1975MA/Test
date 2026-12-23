"""Sintesi per catalogo, solo aggregati e curve dei conti."""
from pathlib import Path
import numpy as np,pandas as pd
R=Path('eq13t')
c=pd.read_csv(R/'conti.csv')
f=pd.read_csv(R/'fasi.csv')
t=pd.read_csv(R/'prudente_TR.csv').rename(columns={'variante':'ramo'}).assign(area='TR P')
v=pd.read_csv(R/'mesi.csv')
areas=['USA','EU','TR']
method=['UNICA','UO','X']
key=['area','ramo','modello']
a=pd.concat([c,t])
s=a.query("scenario=='base'").set_index(key)[['cagr','dd','sharpe','finale','ordini','stop','costi']].join(a.pivot(index=key,columns='scenario',values='cagr').drop(columns='base'))
s.to_csv(R/'sintesi.csv',float_format='%.12g')
def pc(x):return f'{100*x:.2f}%'.replace('.',',').replace('-','−')
def num(x):return f'{x:,.0f}'.replace(',','.')
def table(cols,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in cols)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def plot(area):
 q=v[(v.area==area)&(v.modello=='X')].pivot(index='data',columns='ramo',values='capitale')
 assert len(q)==83
 mx=q.max().max();step=10000 if mx<55000 else 20000
 high=np.ceil(mx/step)*step
 X=lambda j:65+464*j/82
 Y=lambda x:214-202*x/high
 svg=f'<svg role="img" aria-label="Capitale mensile di X in {area}" viewBox="0 0 545 245">'
 for val in np.arange(0,high+1,step):
  y=Y(val)
  svg+=f'<path d="M65 {y}h465" stroke="#d7e0e5"/><text x="57" y="{y+4}" text-anchor="end">{num(val)}</text>'
 for j in range(0,83,12):svg+=f'<text x="{X(j)}" y="235" text-anchor="middle">{2020+j//12}</text>'
 for k,color in [('C','#006a65'),('A','#ad491a')]:
  pts=' '.join(f'{X(j):.2f},{Y(val):.2f}' for j,val in enumerate(q[k]))
  svg+=f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.7" stroke-linejoin="round"/>'
  for j,val in enumerate(q[k]):svg+=f'<circle cx="{X(j)}" cy="{Y(val)}" r="3" fill="transparent"><title>{k} · {q.index[j]} · {num(val)}</title></circle>'
 return svg+'</svg>'
out="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · Tre cataloghi ETF</title><style>
*{box-sizing:border-box}body{max-width:1100px;margin:auto;padding:3vw;background:#f6f7f5;color:#182f3a;font:16px/1.53 system-ui,sans-serif}h1{font-size:clamp(28px,5vw,46px);line-height:1.13;letter-spacing:-.04em;margin:12px 0 22px}header{border-top:5px solid #006a65;padding-top:16px}small{color:#006a65;font-weight:720;letter-spacing:.07em}h2{font-size:23px;margin:32px 0 8px}p{max-width:86ch}section{border-top:1px solid #c9d6d5;margin-top:30px;break-inside:avoid}.scroll{overflow:auto}table{border-collapse:collapse;min-width:100%;font-size:14px;white-space:nowrap;font-variant-numeric:tabular-nums;background:white}td,th{padding:9px 11px;text-align:right;border-bottom:1px solid #dfe6e4}td:first-child,th:first-child{text-align:left}th{background:#203e49;color:white}tr:hover{background:#eaf3f1}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:12px}article{padding:14px;background:white}svg{width:100%;font-size:14px;fill:#41555d}footer{margin:28px 0;font-size:14px}b{color:#006a65}strong{color:#ad491a}@media print{body{padding:0;background:white}td,th{padding:4px 5px;color:#182f3a}table{font-size:11px}article{padding:2px}.grid{grid-template-columns:repeat(3,1fr)}}</style>
<header><small>PERSEO &nbsp; / &nbsp; EQ13T &nbsp; · &nbsp; 23 DICEMBRE 2026</small><h1>La scelta degli ETF cambia il risultato in tutti e tre i mercati</h1>
<p>Dal 2 gennaio 2020 al 2 novembre 2026, 82 mesi. Con i piani storici, UNICA guida negli USA. X chiude davanti in Europa e su Trade Republic. Ricostruendo la selezione in autonomia, negli USA X scende dal 42,50% all’1,72% annuo.</p></header>
<h2>Come crescono 10.000 unità investite in X</h2><p><b>━━ Selezione storica completa C</b> &nbsp; <strong>━━ Selezione autonoma A</strong><br>Valori alla prima apertura del mese. Ogni grafico ha la propria scala verticale. I cali massimi in tabella usano tutte le aperture.</p><div class="grid">"""
for m,n,unit in [('USA',76,'USD'),('EU',159,'EUR'),('TR',1848,'EUR')]:
 out+=f'<article><b>{m} · {num(n)} codici · {unit}</b>{plot(m)}<b>C &nbsp;{num(s.loc[(m,"C","X"),"finale"])}</b> &nbsp; <strong>A &nbsp;{num(s.loc[(m,"A","X"),"finale"])}</strong></article>'
out+='</div>'
for k,title,desc in [('C','Con i piani storici','La versione C conserva le priorità U109, la graduatoria e le date archiviate. USA ed EU hanno solo rinnovi mensili. TR include anche 23 revisioni.'),('A','Con la selezione autonoma','La versione A usa 13 piani iniziali basati sul rendimento a 63 sedute, 66 piani U19 e 3 piani M5 per ogni area. Il modello X supera di poco UNICA in Europa, con un calo maggiore.')]:
 rows=[]
 for m in areas:
  for b in method:
   z=s.loc[(m,k,b)]
   rows.append([m,b,pc(z.cagr),pc(z.dd),f'{z.sharpe:.2f}'.replace('.',','),num(z.finale),num(z.ordini),pc(z.ritardo),pc(z.congiunto)])
 out+='<section><h2>'+title+'</h2><p>'+desc+'</p>'+table(['Area','Strategia','CAGR','Calo max','Sharpe','Capitale','Ordini','CAGR +1 seduta','Stress'],rows)+'</section>'
out+='<section><h2>Quanto contano i titoli scelti?</h2><p>CAGR a date comuni con metà capitale per ciascun ETF della coppia di X, senza protezioni. Le ultime due colonne ripristinano pesi e difese di X. La differenza fra mensile e completa misura le revisioni solo su TR.</p>'
out+=table(['Area','50/50 autonoma','50/50 storica','X autonoma allineata','X storica mensile','X completa'],[[m]+[pc(s.loc[(m,k,b),'cagr']) for k,b in [('AM','PARI_X'),('CM','PARI_X'),('AM','X'),('CM','X'),('C','X')]] for m in areas+['TR P']])+'</section>'
out+='<section><h2>Prima e dopo gennaio 2024</h2><p>Rendimenti annui composti di X in continuità, con separazione alla prima apertura del 2024. I due intervalli durano 48 e 34 mesi.</p>'
g=f.query("modello=='X' and scenario=='base'").set_index(['area','ramo','periodo'])
out+=table(['Area','A 2020–23','A 2024–26','C 2020–23','C 2024–26'],[[m]+[pc(g.loc[(m,k,r),'cagr']) for k in 'AC' for r in ['prima','dopo']] for m in areas])+'</section>'
out+='<section><h2>Trade Republic con vincoli di liquidità</h2><p>Il conto prudente TR P di EQ13 usa quote intere e aperture nominali Xetra come approssimazione. Acquisti entro l’1% del volume mediano delle 20 sedute precedenti e 50 punti base aggiuntivi per vendite oltre il 5%. Quattro ordini di X trovano un volume giornaliero riportato pari a zero in ciascuna delle due versioni base A e C. L’esecuzione effettiva rimane incerta.</p>'
rows=[]
for k in ('A','CM','C'):
 for b in method:
  z=s.loc[('TR P',k,b)]
  rows.append([k,b,pc(z.cagr),pc(z.dd),num(z.finale)+' €',pc(z.ritardo),pc(z.congiunto)])
out+=table(['Piano','Strategia','CAGR','Calo max','Capitale','CAGR +1 seduta','Stress'],rows)+'</section>'
out+='<footer><b>Metodo e limiti</b><p>Le prime tabelle usano i tre cataloghi interi separati con quote frazionarie, prezzi rettificati e senza vincoli di volume. UNICA è il riferimento. UO aggiunge il riesame settimanale. X usa pesi dinamici, riesame settimanale e protezioni differenti. Costi di 15 punti base per lato più un’unità per ordine e altri 10 punti base sugli stop. Stress con 30 punti base per lato, una seduta di ritardo e 20 punti base sugli stop. Sharpe mensile annualizzato a tasso zero. Imposte e liquidazione finale escluse.</p><p>Piani di EQ12 congelati, stime progressive e storico già studiato. La selezione storica importa dati esterni e non dimostra che il modello autonomo sappia riprodurla. Cataloghi retrospettivi, senza verifica completa della disponibilità dei singoli strumenti all’epoca. Nessuna promozione operativa.</p></footer></html>'
Path('Perseo_EQ13T.html').write_text(out)
