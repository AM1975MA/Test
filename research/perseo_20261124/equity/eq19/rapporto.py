"""Rapporto HTML offline. Eseguire dopo stat.py e lettura.py."""
from pathlib import Path
import pandas as pd,numpy as np,math,html,json
R=Path('eq19');read=lambda k:pd.read_csv(R/(k+'.csv'))
def num(v):return f'{v:.2f}'.replace('.',',')
def pct(v):return num(v*100)+'%'
def pt(v):return ('+' if v>0 else '')+(f'{v*100:.4f}'.replace('.',',') if 0<abs(v)<0.00005 else num(v*100))
def euro(v):return f'{v:,.0f}'.replace(',','.')+' €'
def table(head,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+t+'</th>' for t in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def makechart(series):
 cols=['#08685f','#86491b','#637c9d']; w=830;v=245
 lim=math.ceil(max(max(x) for x in series.values())/5000)*5000
 rx=lambda x:64+745*x/82
 ry=lambda y:216-y*202/lim
 out='<svg viewBox="0 0 830 245" role="img" aria-label="Capitale mensile simulato in euro">'
 for y in range(0,lim+1,5000):
  out+=f'<path d="M64 {ry(y)}H809" stroke="#dfe6e8"/><text x="54" text-anchor="end" y="{ry(y)+4}">{y//1000} mila</text>'
 for i in range(7):
  out+=f'<text x="{rx(i*12)}" y="238">{2020+i}</text>'
 for (label,a),color in zip(series.items(),cols):
  pts=' '.join(f'{rx(i):.1f},{ry(y):.2f}' for i,y in enumerate(a))
  out+=f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.6" stroke-linejoin="round"><title>{label}</title></polyline>'
 return out+'</svg>'+' '.join(f'<b style="color:{c}">● {x} &nbsp;</b>' for x,c in zip(series,cols))
s=read('sintesi');base=s.query("versione=='EQ17' and scenario=='base'").set_index('modello')
z=read('contrasti');gate=z.query("modello=='R149' and contro=='U109'")
r=base.loc['R149'];u=base.loc['U109']
meta=json.loads((R/'verdetto.json').read_text())
ok=gate.differenza.gt(0).all() and meta['tempi']
labels={'R149':'149 ricostruito','U109':'U109','H149':'149 storico','R76':'74 in comune','HL':'Locale','C149':'149 a copertura pari','C76':'74 a copertura pari'}
names={'base':'Base','costo':'30 pb per lato','ritardo':'Ritardo','congiunto':'Combinato'}
h="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo | EQ19</title>
<style>*{box-sizing:border-box}body{background:#edf1f3;color:#193248;font:16px/1.53 system-ui,sans-serif;margin:0}main{max-width:1020px;margin:auto;background:white;padding:clamp(16px,5vw,55px)}header{border-top:5px solid #08685f;padding-top:16px}h1{font-size:clamp(28px,4.7vw,46px);line-height:1.12;letter-spacing:-.04em;margin:15px 0}h2{font-size:23px;margin:32px 0 10px;line-height:1.27}small,.note{color:#53677b;font-size:14px}small{letter-spacing:.08em;font-weight:650}section{break-inside:avoid}aside{background:#e8f4f1;padding:20px;border-left:4px solid #08685f;margin:18px 0}.scroll{overflow:auto}table{border-collapse:collapse;min-width:100%;font-size:14px;font-variant-numeric:tabular-nums}th,td{text-align:right;white-space:nowrap;padding:10px 11px;border-bottom:1px solid #e1e8ed}th{background:#203d52;color:white;font-size:13px;font-weight:550}td:first-child,th:first-child{text-align:left}tbody tr:nth-child(even){background:#f4f7f9}svg{display:block;width:100%;font:13px system-ui;fill:#53677b;margin:14px 0}a{color:#08685f}footer{margin-top:30px;border-top:1px solid #cdd8dd;padding-top:13px} @media print{body{background:white}main{padding:0}td,th{padding:6px 5px;font-size:11px}.scroll{overflow:visible}h2{break-after:avoid}table{break-inside:avoid}}</style><main><header><small>PERSEO &nbsp; / &nbsp; EQ19 &nbsp; / &nbsp; 24 DIC 2026</small><h1>Quanto vale la graduatoria USA su Trade Republic?</h1>Simulazione mensile dal 2 gennaio 2020 al 2 novembre 2026 · 82 rinnovi · Due ETF al 50% senza protezioni</header>"""
h+=f'<aside><b>{"Criterio per EQ20 superato" if ok else "EQ20 non avviato"}</b><br>'+meta['lettura']+'</aside>'
h+='<section><h2>Le quattro condizioni economiche</h2>'
h+=table('Scenario|Misura|Δ CAGR, punti|Intervallo simultaneo 95%|Senza i 3 mesi migliori',[[names[v.scenario],v.perimetro if v.perimetro=='catalogo' else 'mediana appaiata',pt(v.differenza),pt(v.inf_primaria)+' / '+pt(v.sup_primaria),pt(v.senza3)] for v in gate.itertuples()])
h+='<p class="note">Il confronto è tra 149 ricostruito e U109. Per aprire EQ20 tutti e quattro gli scarti devono essere positivi e i dati devono precedere le decisioni. I 90 panieri condividono titoli e periodi. Le bande usano 5.000 ricampionamenti degli stessi blocchi di sei mesi. Le omissioni ricompongono i rendimenti residui annualizzati su 12 mesi senza rieseguire gli ordini.</p></section>'
h+='<section><h2>Catalogo TR e 90 panieri</h2>'
h+=table('Selezione|CAGR|Calo max|Sharpe|Capitale|Mediana 90|Vittorie¹',[[labels[k],pct(v.cagr),pct(v.dd),num(v.sharpe),euro(v.finale),pct(v.mediana),str(v.vinti)+'/90' if k!='U109' else '—'] for k in labels for v in [base.loc[k]]])
h+='<p class="note">¹ Contro U109 sui singoli panieri. Le prime quattro misure si riferiscono al catalogo completo. La differenza fra mediane può divergere dalla mediana dei 90 scarti.</p></section>'
d=read('serie')
h+='<section><h2>Da 10.000 euro sul catalogo completo</h2>'+makechart({labels[k]:np.r_[10000,d[d.modello==k].capitale] for k in ['R149','U109','R76']})+'</section>'
a=read('annuali');h+='<section><h2>Rendimenti per anno</h2>'
h+=table('Anno|149|U109|74|Mediana 149|Mediana U109',[[str(y)+(' fino a ottobre' if y==2026 else '')]+[pct(g.set_index('modello').loc[k,col]) for col,ks in [('catalogo',['R149','U109','R76']),('mediana',['R149','U109'])] for k in ks] for y,g in a.groupby('anno')])+'</section>'
h+='<section><h2>La fonte del vantaggio</h2><p>'+meta['copertura']+'</p>'
h+=table('Confronto|Catalogo, punti|Panieri, punti',[[labels[aa]+' − '+labels[bb]]+[pt(v) for v in g.differenza] for (aa,bb),g in z[z.scenario=='base'].groupby(['modello','contro'],sort=False)])
h+='<p class="note">Il controllo ristretto usa 74 strumenti comuni ai 149 e ai 76 regionali. In assenza di equivalenti si ricorre alla graduatoria locale. A copertura pari, se una delle due fonti manca di una coppia completa, entrambe usano la coppia locale.</p></section>'
h+='<section><h2>Costi ed esecuzione</h2>'
h+=table('Scenario|CAGR 149|CAGR U109|Calo 149|Calo U109|Vittorie|Δ mediano',[[names[k],pct(a.cagr),pct(b.cagr),pct(a.dd),pct(b.dd),str(a.vinti)+'/90',pt(a.delta_mediana)] for k in names for f in [s[(s.versione=='EQ17')&(s.scenario==k)].set_index('modello')] for a,b in [(f.loc['R149'],f.loc['U109'])]])
h+='<p>'+meta['conto']+'</p><p class="note">Quote intere, 1 € per ordine più 15 punti base per lato, limite di acquisto all’1% del volume mediano precedente su 20 sedute, margine 5%, 50 punti base extra sulle vendite oltre il 5%. Lo stress combina 30 punti base per lato e un’apertura di ritardo. Distribuzioni lorde, imposte e liquidazione finale escluse.</p></section>'
h+='<section><h2>Controlli e limiti</h2><p>'+meta['metodo']+'</p><p>'+meta['estero']+'</p><p>Le aperture Xetra servono da approssimazione. Il catalogo retrospettivo non certifica la negoziabilità sul broker nel passato. I primi 24 mesi precedono il lancio italiano. Lo storico è già stato esplorato. UNICA e F7 storico restano invariati.</p></section>'
h+='<footer class="note">Perseo ETF · Prova storica di ricerca · Nessun ordine reale · <a href="https://github.com/AM1975MA/Test/blob/6603592937ca840f1efdff0b5a1171b58ca62196/research/perseo_20261124/equity/eq19/PIANO.md">Piano registrato</a></footer></main></html>'
Path('../Perseo_EQ19.html').write_text(h)
