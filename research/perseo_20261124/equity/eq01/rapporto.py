import pandas as pd,numpy as np, json
from pathlib import Path
df=pd.read_csv('stock/out/passivi_settore.csv').sort_values('cagr',ascending=False)
u=pd.read_csv('stock/out/universo.csv',keep_default_na=False)
dates=pd.read_csv('tmpstock/passivi_nav.csv',parse_dates=['data']).set_index('data')
fmt=lambda f: f'{f*100:.2f}%'.replace('.',',')
labels=dict(zip(sorted(u.settore.unique()),['Comunicazioni','Consumi discrezionali','Beni di prima necessità','Energia','Finanza','Sanità','Industria','Tecnologia','Materiali','Immobiliare','Servizi di pubblica utilità']))
a="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · EQ01</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f4;color:#142e3c;font:16px/1.53 system-ui,sans-serif}
main{width:min(1040px,96%);margin:1em auto 4em}header,section{padding:clamp(16px,3vw,34px);border:1px solid #dfe6e2;border-radius:16px;margin:14px 0;background:white}
header{background:#123244;color:white}header p{color:#dfebec;max-width:760px}h1{font-size:clamp(29px,5vw,47px);letter-spacing:-.04em;margin:.2em 0;line-height:1.12}h2{font-size:1.45em;margin:0 0 .45em;line-height:1.18}
small{font-size:.85em;color:#476174}header small{color:#9fe0ce;font-weight:650;letter-spacing:.08em}p{margin:.5em 0 1em}p:last-child{margin-bottom:0}b{font-weight:680}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:.92em}th,td{text-align:right;border-bottom:1px solid #dee5e5;padding:9px 5px}th:first-child,td:first-child{text-align:left}th{font-size:.89em;color:#4a6271}tr:last-child td{border-bottom:0}.scroll{overflow:auto}td span{display:inline-block;background:#227d74;height:9px;border-radius:2px}.panel{background:#fffaf0;border-color:#efdbb3}a{color:#126575}svg{display:block;width:100%;min-width:500px}input,select{font-size:1em;max-width:100%;padding:9px;border:1px solid #acbdc1;border-radius:6px;margin:.4em .5em .4em 0}
#list{max-height:300px;overflow:auto;line-height:2}#list span{display:inline-block;width:6em;text-align:center;background:#e9f1f0;color:#153e42;border-radius:4px;margin:2px;font:14px/2 ui-monospace,monospace}
@media(max-width:600px){table{font-size:13px}th,td{padding:6px 4px}body{font-size:15px}}@media print{body{background:white}section,header{break-inside:avoid}#ricerca{display:none}}
</style><main><header><small>PERSEO &nbsp; / &nbsp; EQ01 &nbsp; / &nbsp; 22 DIC 2026</small><h1>Mille azioni USA in 11 settori</h1><p>Quotazioni dal 2 gennaio 2020 al 2 novembre 2026. Confronti passivi in dollari dal 2 gennaio 2024. Dati verificati su 1.718 sedute.</p></header>
<section class="panel"><h2>Confronto attivo in attesa</h2>Le priorità ORIG e U109 disponibili identificano ETF. Il selettore azionario U94 proposto cambia la scelta dei titoli. Il simulatore per UNICA, UO, X ed E0414 è pronto e verificato su dati di prova. I numeri che seguono riguardano solo acquisti iniziali mantenuti fino a fine periodo.</section>
<section><h2>Il peso iniziale dei settori incide poco</h2><p>Con pari peso a ciascuna azione il CAGR è del 13,34%. Con pari capitale iniziale per ciascun settore scende al 13,24%. SPY supera entrambi e ha un calo massimo inferiore.</p>
<div class="scroll"><table><thead><tr><th>Acquisto iniziale</th><th>Finale USD</th><th>CAGR</th><th>Calo max</th><th>Sharpe</th><th>Sortino</th></tr></thead><tbody>"""
colors=['#067568','#ca7418','#214a9a']
for i,r in pd.read_csv('stock/out/passivi.csv').iterrows():
 name=['Pari peso per azione','Pari peso per settore','SPY'][i]
 a+=f'<tr><td style="color:{colors[i]}"><b>{name}</b></td><td>{r.finale:,.0f}</td><td>{fmt(r.cagr)}</td><td>{fmt(r.drawdown)}</td><td>{r.sharpe:.2f}</td><td>{r.sortino:.2f}</td></tr>'.replace(f'{r.finale:,.0f}',f'{r.finale:,.0f}'.replace(',','.')).replace(f'{r.sharpe:.2f}',f'{r.sharpe:.2f}'.replace('.',',')).replace(f'{r.sortino:.2f}',f'{r.sortino:.2f}'.replace('.',','))
a+='</tbody></table></div><div class="scroll"><svg viewBox="0 0 860 290" role="img" aria-label="Patrimonio giornaliero da diecimila dollari alle aperture">'
h=lambda x: 255-215*(x-8000)/10000
xx=lambda dt: 65+(dt-dates.index[0]).days/(dates.index[-1]-dates.index[0]).days*775
for k in range(8000,18001,2000):
 a+=f'<path d="M65 {h(k)}H840" stroke="#d8e2e4"/><text x="58" y="{h(k)+4}" text-anchor="end" fill="#466171" font-size="14">{k//1000}.000</text>'
for t in dates.index[[0,*[dates.index.searchsorted(s) for s in ("2024-07","2025","2025-07","2026","2026-07")],-1]]:
 a+=f'<text x="{xx(t)}" y="280" text-anchor="middle" fill="#466171" font-size="13">{t.strftime("%m/%y")}</text>'
for i,col in enumerate(dates):
 points=' '.join(f'{xx(t):.1f},{h(v):.1f}' for t,v in dates[col].items())
 a+=f'<polyline points="{points}" stroke="{colors[i]}" fill="none" stroke-width="1.85"/>'
a+='''</svg></div><small>10.000 USD iniziali, frazioni, apertura rettificata, senza costi, imposte o cambio. Calo massimo sulle aperture giornaliere. Sharpe e Sortino annualizzati su 34 rendimenti mensili, soglia zero.</small></section>
<section><h2>258 titoli su 1.000 superano SPY</h2><p>695 chiudono in utile. Il titolo mediano rende l’8,26% annualizzato. I primi dieci contribuiscono al 15,55% del guadagno totale del paniere equiponderato.</p>
<div class="scroll"><table><thead><tr><th>Settore</th><th>N.</th><th colspan="2">CAGR del settore</th><th>Calo max</th><th>Oltre SPY</th></tr></thead><tbody>'''
for r in df.itertuples():
 a+=f'<tr><td>{labels[r.settore]}</td><td>{r.titoli}</td><td style="width:22%;text-align:left"><span style="width:{400*r.cagr}%"></span></td><td>{fmt(r.cagr)}</td><td>{fmt(r.drawdown)}</td><td>{round(r.titoli*r.quota_batte_SPY)}</td></tr>'
a+='''</tbody></table></div><small>Ogni portafoglio di settore parte con le azioni equiponderate. La colonna finale conta i singoli titoli che hanno superato SPY.</small></section>
<section id="ricerca"><h2>Esplora il campione</h2><input placeholder="Cerca ticker" aria-label="Cerca ticker" id="query"><select id="sett" aria-label="Settore"><option value="">Tutti i settori</option>'''
for code,name in labels.items():a+=f'<option value="{code}">{name}</option>'
a+='''</select><b id="num"></b><div id="list"></div></section>
<section><h2>Come leggere questa prova</h2><p>I settori sono i gruppi economici dei componenti USA di <a href="https://www.ishares.com/us/products/239714/ishares-russell-3000-etf">IWV</a> al 18 dicembre 2026. La composizione è successiva al periodo misurato e può escludere società scomparse. Le differenze osservate sono retrospettive.</p>
<p>Dal bacino di 1.460 candidati con dati <a href="https://huggingface.co/datasets/AmirTrader/YahooFinance/tree/b1680c9e2540e90de106283894267a7f75d870fb">Yahoo Finance raccolti tramite yfinance</a>, 1.138 superano i controlli preliminari dopo le esclusioni. Selezione a rotazione fra settori per controvalore mediano nel 2023. Nessuna lista dinamica.</p>
<p>1.717.998 barre valide. HTO l’8 novembre 2024 e CAPR il 29 luglio 2026 hanno volume nullo. Si usa la chiusura precedente per valorizzare il conto. Le rettifiche sono quelle della fonte al download. <a href="PROOF">Documentazione e controlli su Test</a>.</p></section></main>
<script>const TICKERS='''+json.dumps(u[['ticker','settore']].values.tolist())+''';
function show(){const v=document.querySelector('#query').value.toUpperCase().trim(),s=document.querySelector('#sett').value,match=TICKERS.filter(([t,x])=>t.includes(v)&&(!s||x===s));document.querySelector('#num').textContent=match.length+' titoli';document.querySelector('#list').innerHTML=match.map(([t,x])=>'<span title="'+x+'">'+t+'</span>').join('')}
document.querySelector('#query').oninput=show;document.querySelector('#sett').onchange=show;show()</script></html>'''
import sys
Path('stock/Perseo_EQ01.html').write_text(a.replace('PROOF','https://github.com/AM1975MA/Test/blob/d591db1540c83aaa884ae1dc472ce042a9142363/research/perseo_20261124/equity/eq01/README.md'))
