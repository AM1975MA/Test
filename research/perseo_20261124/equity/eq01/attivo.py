"""Rapporto autonomo per l'esecuzione registrata. Legge solo gli aggregati in Test."""
from pathlib import Path
import pandas as pd,numpy as np,json
s=Path(__file__).parent
def read(n):return pd.read_csv(s/'out'/(n+'.csv'))
tab=read('conti');r=read('mensili');p=read('passivi');pm=read('passivi_mesi');ds=read('periodi')
types=['base','cost','lag','joint']
names=['UNICA','UO','X','E0414']
def pct(x):return f'{100*x:.2f}%'.replace('.',',')
data={}
for sc in types:
    vals=[]
    for k in names+['SPY','Equiponderato']:
        if k in names:
            a=tab.query('scenario==@sc and strategia==@k and paniere==0').iloc[0]
            rr=r.query('scenario==@sc and strategia==@k').rendimento.to_numpy()
            costs=[int(a.ordini),int(a.stop),round(a.costi)]
        else:
            a=p[p.nome==k].iloc[0];rr=pm[k].to_numpy();costs=['—','—','—']
        line=np.round(10000*np.cumprod(np.r_[1,1+rr]),2)
        assert abs(line[-1]-a.finale)<.01 and len(line)==35
        vals.append([k,pct(a.cagr),pct(a.drawdown),round(a.sharpe,2),round(a.sortino,2),round(a.finale),*costs,line.tolist()])
    data[sc]=vals
def table(header,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in header.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
year=table('Strategia|2024|2025|2026 al 2 nov',[[k,*[pct(z) for z in ds.query('nome==@k').rendimento]] for k in names+['SPY','Equiponderato']])
cross=table('Strategia|Base|Costi doppi¹|Ritardo|Combinato',[[k,*[data[t][j][1] for t in types]] for j,k in enumerate(names)])
rob=read('robustezza');diag=read('sensibilita').set_index('strategia')
sub=table('Strategia|Mediana base|Mediana stress|Vince su SPY²|In perdita sotto stress',[[k,*[pct(rob.query('strategia==@k and scenario==@t').mediana_800.iloc[0]) for t in ('base','joint')],str(diag.loc[k,'batte_SPY_base'])+'/20',str(diag.loc[k,'perdite_stress'])+'/20'] for k in names])
a="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · EQ01 · Strategie su 1.000 azioni</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#163444;background:#edf2f2;font:16px/1.53 system-ui,sans-serif}
main{width:min(1060px,96%);margin:16px auto}section,header{padding:clamp(16px,3vw,32px);border:1px solid #d6e0e0;border-radius:16px;background:white;margin:14px 0}
header{background:#102f40;color:white}header p{max-width:780px;color:#e4eff1}h1{font-size:clamp(26px,4vw,41px);line-height:1.13;letter-spacing:-.03em;margin:12px 0}h2{font-size:1.38em;margin:0 0 .45em;line-height:1.2}
p{margin:.5em 0 1em}p:last-child{margin-bottom:0}small{display:block;color:#4b6170;font-size:.86em;margin-top:8px}header small{color:#a7e6d9;font-weight:650;letter-spacing:.1em;margin:0}
.scroll{overflow:auto}table{border-collapse:collapse;min-width:100%;font-size:.92em;white-space:nowrap;font-variant-numeric:tabular-nums}th,td{text-align:right;border-bottom:1px solid #dfebed;padding:8px}th:first-child,td:first-child{text-align:left;padding-left:1px;font-weight:650}th{font-size:.87em;color:#526874}tr:last-child td{border-bottom:0}
button{color:#193848;background:#ecf0f3;border:0;border-radius:8px;padding:10px;font-weight:650;cursor:pointer;margin:3px}button[aria-pressed=true]{color:white;background:#096e64}
svg{display:block;min-width:570px;width:100%}.warn{background:#fffaf0;border-color:#e4d7b9}a{color:#036456}
@media print{section,header{break-inside:avoid}button[aria-pressed=false]{display:none}body{background:white}table{font-size:11px}}
</style>
<main><header><small>PERSEO &nbsp; / &nbsp; EQ01 &nbsp; / &nbsp; 22 DIC 2026</small><h1>UNICA guida il confronto, ma nel 2026 perde il 39,25%</h1><p>Le quattro strategie scelgono fra tutte le 1.000 azioni USA e condividono la stessa coppia ogni mese. Il risultato dipende molto da pochi titoli e dall’apertura a cui si riesce a negoziare.</p></header>
<section><h2>Da 10.000 USD al patrimonio finale</h2>
<p>Dal 2 gennaio 2024 al 2 novembre 2026. Seleziona un’ipotesi di esecuzione per cambiare grafico e tabella. I riferimenti passivi restano lordi.</p>
<div id="buttons"><button onclick="draw(0)">Base</button><button onclick="draw(1)">Costi maggiori</button><button onclick="draw(2)">Ritardo di 1 seduta</button><button onclick="draw(3)">Combinato</button></div>
<small id="desc"></small><div class="scroll"><svg id="chart" role="img" aria-label="Patrimonio in dollari alle prime aperture mensili" viewBox="0 0 920 302"></svg></div>
<div class="scroll"><table><thead><tr><th>Strategia</th><th>CAGR</th><th>Calo max</th><th>Sharpe</th><th>Sortino</th><th>Finale USD</th><th>Ordini</th><th>Stop</th><th>Costi USD</th></tr></thead><tbody id="results"></tbody></table></div>
<small>Grafico alle prime aperture mensili. Il calo massimo è misurato sulle aperture giornaliere e può superare quello visibile sul grafico. Le colonne dei costi sommano importi nel tempo, su capitali variabili.</small></section>
<section><h2>Chi ha prodotto il rendimento?</h2>
<p>Alle stesse date, comprare le coppie al 50% ciascuna e mantenerle fino al piano successivo produce un CAGR del <b>57,19%</b> dopo i costi base. UNICA raggiunge il 56,12% e contiene il calo massimo dal 54,71% al 45,52%. Nel 2026 la coppia semplice perde il 34,39%, meno di UNICA.</p>
"""+year+"""<small>Rendimenti cumulati fra le prime aperture di gennaio. L’ultimo periodo è parziale. Le coppie mensili sono fissate alla seconda seduta.</small>
<p>La sanità contribuisce per 29.655 USD all’utile di UNICA di 25.333 USD. CTMX da sola contribuisce per 15.996 USD. È una somma contabile sugli ordini eseguiti. Escludere un titolo a monte cambierebbe la sequenza dei capitali investiti.</p>
<p>Togliendo a posteriori marzo e luglio 2024 e settembre 2025, i tre mesi più redditizi di UNICA, il CAGR sui mesi rimasti scende al 19,77% contro il 17,68% di SPY sulle stesse date. Questa verifica descrive la concentrazione e non rappresenta una regola di investimento.</p></section>
<section><h2>Il costo del ritardo</h2>"""+cross+"""<small>¹ Raddoppia la parte proporzionale da 15 a 30 punti base per lato. La commissione resta di 1 USD a ordine. Lo scenario combinato aggiunge il ritardo e 10 punti base sugli stop.</small>
<h2 style="margin-top:24px">Venti sottocampioni di 800 azioni</h2>"""+sub+"""<small>² Numero di sottocampioni che superano SPY nello scenario base. Campioni statici sovrapposti, stesso addestramento e stesso calendario. La prova principale lascia tutti i 1.000 titoli acquistabili.</small>
<p>UO supera UNICA in 13 sottocampioni su 20 in condizioni base e in 5 su 20 nello scenario combinato. Sul paniere intero il differenziale annuo UO meno UNICA è di −1,18 punti. Il ricampionamento a blocchi di sei mesi dà un intervallo centrale del 95% da −15,75 a +10,31 punti. L’ordine fra le due strategie resta incerto.</p></section>
<section class="warn"><h2>Limiti della prova</h2><p>Le fotografie ORIG e U109 degli ETF sono sostituite da una selezione comune U94 con priorità U46 e sostituzione F7. Le calibrazioni ETF trasferibili sono mantenute. L’universo deriva da una composizione di dicembre 2026 successiva al test. Le aziende scomparse possono mancare. Le verifiche temporali sui segnali non eliminano questa distorsione.</p>
<p>34 intervalli mensili, quote frazionarie, stop simulati su barre giornaliere, nessuna imposta o conversione EUR. Sharpe e Sortino annualizzati con riferimento zero. Nessuna validazione di prezzi eseguibili su Trade Republic. <a href="PROVA">Piano e controlli</a>.</p></section></main>
<script>const D="""+json.dumps(data,ensure_ascii=False,separators=(',',':'))+""";
const colors=['#00685d','#ac5316','#4c53b9','#932f6a','#26384b','#697985'],sc=['base','cost','lag','joint'];
const el=id=>document.getElementById(id);
function draw(n){
const rows=D[sc[n]]; document.querySelectorAll('button').forEach((b,j)=>b.setAttribute('aria-pressed',j===n));
el('desc').textContent=['1 USD e 15 punti base per ordine.','1 USD e 30 punti base per ordine.','Condizioni base con una seduta di ritardo.','30 punti base, una seduta di ritardo e ulteriori 10 punti base sugli stop.'][n];
const top=Math.ceil(Math.max(...rows.flatMap(r=>r[9]))/10000)*10000;
const x=i=>68+i*24,y=v=>265-243*v/top;
let out='';
for(let v=0;v<=top;v+=top>50000?20000:10000){out+='<path d="M66 '+y(v)+'H886" stroke="#dce6e6"/><text x="58" y="'+(y(v)+4)+'" text-anchor="end" fill="#466171" font-size="14">'+v.toLocaleString('it-IT')+'</text>'}
for(let i of [0,6,12,18,24,30,34])out+='<text x="'+x(i)+'" y="289" text-anchor="middle" fill="#466171" font-size="14">'+String(i%12+1).padStart(2,'0')+'/'+(24+Math.floor(i/12))+'</text>';
rows.forEach((r,j)=>{out+='<polyline points="'+r[9].map((v,i)=>x(i)+','+y(v)).join(' ')+'" fill="none" stroke="'+colors[j]+'" stroke-width="'+(j===0?3:2)+'" stroke-dasharray="'+(j==1?'7 4':j===5?'3 3':'none')+'"><title>'+r[0]+'</title></polyline>'});
el('chart').innerHTML=out;
el('results').innerHTML=rows.map((r,j)=>'<tr><td style="color:'+colors[j]+'">● '+r[0]+'</td>'+r.slice(1,9).map(v=>'<td>'+v.toLocaleString('it-IT')+'</td>').join('')+'</tr>').join('');
}draw(0)</script></html>"""
(s/'Perseo_EQ01_attivo.html').write_text(a.replace('PROVA','https://github.com/AM1975MA/Test/blob/9565f81144a2dc1a3f4705d9b552d0fc24810ed1/research/perseo_20261124/equity/eq01/AVVIO.md'))
