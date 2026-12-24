from pathlib import Path
import pandas as pd,numpy as np,markdown2,json
C=Path('eq19c')
src=(C/'README.md').read_text()
body=markdown2.markdown(src,extras=['tables']).replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
d=pd.read_csv('tmp19c/giorni.csv',index_col=0)
cols=['CASSA','R149','U109']
colors=['#067761','#bd531e','#42558b']
def plot(s):
 svg='<svg viewBox="0 0 760 278" role="img" aria-label="Patrimonio giornaliero del catalogo, in euro">'
 x=np.linspace(65,740,len(d))
 for n in range(5000,35000,5000):
  y=244-(n-3500)/135
  svg+=f'<path d="M65 {y}H740" stroke="#cfdddf"/><text x="54" y="{y+5}" text-anchor="end">{n//1000}.000</text>'
 for yr in range(2020,2027):
  i=np.where(d.index.str.startswith(str(yr)))[0][0]
  svg+=f'<text x="{x[i]}" y="267">{yr}</text>'
 a,b=[x[d.index.get_loc(day)] for day in ['2024-07-11','2025-04-07']]
 svg+=f'<rect x="{a}" y="12" width="{b-a}" height="232" fill="#e6c694" opacity=".34"/>'
 for k,c in zip(cols,colors):
  y=244-(d[k+'_'+s]-3500)/135
  assert y.min()>0 and y.max()<250
  pts=' '.join(f'{a:.1f},{b:.1f}' for a,b in zip(x,y))
  svg+=f'<polyline points="{pts}" stroke="{c}" fill="none" stroke-width="1.7" stroke-linejoin="round"/>'
 return svg+'</svg>'
def pct(r):return f'{100*r:+.2f}%'.replace('.',',')
keys=['base','costo','ritardo','congiunto']
names=['Ordinario','Costo doppio','Ritardo','Stress congiunto']
chart='<figure><b>Patrimonio del catalogo TR</b><div class="tabs">'+''.join(f'<button onclick="show({i})" aria-pressed="{str(i==0).lower()}">{n}</button>' for i,n in enumerate(names))+'</div>'
for i,s in enumerate(keys):
 chart+=f'<section {"" if not i else "hidden"}>'+plot(s)+'<div class="legend">'+''.join(f'<b style="color:{c}">{n}　{d[k+"_"+s].iloc[-1]:,.0f} €</b>'.replace(',','.') for k,c,n in zip(cols,colors,['Cassa','Ripiego','U109']))+'</div></section>'
chart+='''<small>La fascia evidenzia il calo comune a cassa e ripiego nello scenario ordinario, dall’11 luglio 2024 al 7 aprile 2025.</small></figure><script>function show(i){document.querySelectorAll('section').forEach((el,j)=>el.hidden=i!==j);document.querySelectorAll('button').forEach((el,j)=>el.setAttribute('aria-pressed',String(i===j)))}</script>'''
body=body.replace('<h2>',chart+'<h2>',1)
annual=pd.read_csv(C/'annuali.csv').pivot(index='anno',columns='modello',values='catalogo')
tbl='<h2>Rendimenti annuali del catalogo</h2><p>Scenario ordinario. Il 2026 comprende dieci mesi fino all’apertura del 2 novembre.</p><div class="scroll"><table><tr><th>Anno</th><th>Cassa</th><th>Ripiego</th><th>U109</th></tr>'
for yr,r in annual.iterrows():
 tbl+=f'<tr><td>{yr}</td>'+''.join(f'<td>{pct(r[c])}</td>' for c in cols)+'</tr>'
tbl+='</table></div><details><summary>Esamina gli 82 rinnovi mensili</summary><div class="scroll"><table><tr><th>Mese</th><th>Equivalenti</th><th>Leader USA</th><th>Cassa</th><th>Ripiego</th><th>U109</th></tr>'
for r in pd.read_csv(C/'mesi.csv').itertuples():
 tbl+=f'<tr><td>{r.mese}</td><td>{r.n}</td><td>{r.usa1} / {r.usa2}</td><td>{pct(r.CASSA_base)}</td><td>{pct(r.R149_base)}</td><td>{pct(r.U109_base)}</td></tr>'
tbl+='</table></div></details>'
body=body.replace('<h2>Verifiche',tbl+'<h2>Verifiche')
style="""*{box-sizing:border-box}body{margin:0;color:#142f3e;background:#edf3f4;font:16px/1.58 system-ui,sans-serif}main{max-width:970px;margin:auto;background:white;padding:clamp(16px,5vw,56px)}header{color:#17665e;letter-spacing:2px;font:700 12px system-ui}h1{font-size:clamp(28px,5vw,44px);line-height:1.13;letter-spacing:-.04em;margin:19px 0}h2{font-size:23px;margin-top:38px;border-top:1px solid #c8d8d6;padding-top:22px;line-height:1.22}a{color:#06685f}p{margin:14px 0}figure{padding:20px;margin:26px 0;background:#f4f8f7;border-radius:12px}small{display:block;color:#546873;margin-top:12px}svg{width:100%;font-size:14px;fill:#37525d}.tabs,.legend{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:14px;margin:12px 0;justify-content:center}.tabs{gap:6px}button{border:1px solid #aec5c0;background:white;cursor:pointer;padding:7px 10px;border-radius:6px;font-weight:600;color:#19443e}button[aria-pressed=true]{color:white;background:#12675b}.scroll{overflow-x:auto;margin:18px 0}table{width:100%;border-collapse:collapse;font:14px system-ui;font-variant-numeric:tabular-nums}th,td{text-align:right!important;padding:10px 11px;border-bottom:1px solid #dfe7e7;white-space:nowrap}th:first-child,td:first-child{text-align:left!important}th{background:#173d49;color:white}tr:nth-child(even){background:#f3f7f7}summary{cursor:pointer;color:#116c64;font-weight:bold}@media(max-width:550px){figure{padding:10px}.legend{gap:6px 12px;font-size:12px}td,th{padding:8px;font-size:13px}svg{font-size:19px}}@media print{main{padding:0}figure,table{break-inside:avoid}h2{break-after:avoid}.scroll{overflow:visible}th{color:#123}th,td{font-size:11px;padding:4px}}"""
Path('../deliver').mkdir(exist_ok=True)
Path('../deliver/Perseo_EQ19C.html').write_text('<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · EQ19C</title><style>'+style+'</style><main><header>PERSEO ETF　/　RICERCA　/　24 DIC 2026</header>'+body+'</main></html>')
