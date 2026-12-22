import pandas as pd,numpy as np
from pathlib import Path
from html import escape
d=Path('J15')
data=pd.read_csv(d/'economia.csv').query("riferimento=='UNICA'").drop(columns=['riferimento'])
base=data.query("area=='TR' and metodo=='apertura' and conto=='P' and scenario=='base' and tipo=='panieri'")
m=pd.read_csv(d/'mesi.csv').query("tipo=='catalogo'")
def num(v):return f'{100*v:.2f}'.replace('.',',')
rows=''.join(f'<tr><td>{r.modello}</td><td>{num(r.cagr)}%</td><td>{num(r.dd)}%</td><td>{int(r.vince) if r.modello!="UNICA" else "—"}</td><td>{r.ordini:g}</td><td>{r.sharpe:.2f}</td></tr>' for r in base.itertuples())
bars=''
for i,r in enumerate(m.itertuples()):
 h=abs(r.log_delta)*670
 bars+=f'<rect x="{12+21*i}" y="{172-h if r.log_delta>0 else 172}" width="15" height="{max(h,.6)}" fill="{"#097467" if r.log_delta>0 else "#b74624"}"><title>{r.mese} · {num(r.log_delta)} punti log</title></rect>'
layers=[
('Disponibilità','37.456 esiti su 47.450 righe TR. Per F7 mancano 2 su 68.','Conservare il calendario. Separare righe non osservate e non acquistabili.'),
('Famiglie','Sul catalogo, Brier J15 di 0,4722 per famiglia e 0,4814 per riga. La differenza deriva dai pesi di valutazione.','Contare ogni famiglia una volta e verificare la negoziabilità della singola linea.'),
('Ampiezza','Miscelare A2 e B peggiora il Brier binario F7 da 0,1515 a 0,1891.','Mantenere B come confronto.'),
('Segno','Brier condizionale 0,2033 contro 0,2243. Accuratezza bilanciata 49,37% alla soglia del 50%.','Verificare la calibrazione su date nuove, senza veto direzionale.'),
('Entità','Errore medio assoluto F7 dal 8,23% al 7,83%.','Isolare gli errori sui ribassi più grandi.'),
('Incertezza','Copertura 73,53% su obiettivo 80%.','Conservare le fasce di riferimento.'),
('Graduatoria','IC 0,1127 contro 0,1108. Solo 14 mesi con due top ten complete.','Resta ORIG.'),
('Rosa','Due famiglie distinte, +1,55 punti lordi su 25 mesi comuni TR e −1,34 negli USA.','Resta F7. Testare separatamente il passaggio dalla rosa agli ordini.'),
('Sostituzioni','Nessuno scambio sul catalogo e uno nei 90 panieri TR.','Frequenza insufficiente per valutare la soglia di mezzo punto.'),
('Costi','Ignorare piccoli cambi di peso lascia invariato il catalogo. Nei panieri 6 vantaggi e 46 parità.','Evitare il filtro fisso.'),
('Dipendenza','Tetto al 75% per coppie molto correlate. Il CAGR sul catalogo scende al 47,62%.','Conservare la riserva attuale.'),
('Pesi','Dimezzare lo sbilanciamento non confermato migliora 72 panieri. In 70 il calo resta entro un punto aggiuntivo.','Ricontrollare da solo. Senza i tre mesi migliori il vantaggio mediano sparisce.'),
('Uscita','Lo stop adattivo riduce gli stop da 28 a 17. Senza L13 il CAGR di J15 scende dal 59,26 al 48,53%.','Studiare in particolare le posizioni già aperte e il rischio nei panieri.'),
('Rientro','L’attesa fissa migliora solo 44 panieri su 90. Togliendola da J15 il CAGR del catalogo sale al 60,32%.','Mantenere SHOCK_DEPTH.'),
('Esecuzione','J15 P, 200 ordini sul catalogo. Nei 90 panieri 45 ordini oltre il volume osservato e 31 privi di conferma della barra. I conteggi possono sovrapporsi.','Servono dati intraday, disponibilità e quotazioni effettive prima di un impiego reale.')]
layer=''.join(f'<article><b>L{i:02d} · {a}</b><p>{b}</p><small>{c}</small></article>' for i,(a,b,c) in enumerate(layers,1))
body="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · J15</title>
<style>*{box-sizing:border-box}body{background:#f5f5ee;color:#192f34;font:16px/1.53 system-ui;margin:0}main{max-width:1050px;margin:auto;padding:30px 5%}header{background:#103638;color:#fff;padding:36px 0}header main{padding-block:0}h1{font:normal clamp(35px,5vw,57px)/1.07 Georgia;max-width:790px;margin:18px 0}h2{font:normal 30px Georgia;margin:38px 0 12px}header p{max-width:710px}strong,small{color:#096459}small{font-size:14px}header small{color:#a5e1d6;letter-spacing:2px}.wrap{overflow:auto}table{border-collapse:collapse;font-variant-numeric:tabular-nums;width:100%;font-size:14px;white-space:nowrap}td,th{padding:9px 10px;text-align:right;border-bottom:1px solid #d5dad6}td:first-child,th:first-child{text-align:left}th{background:#163d40;color:white}tbody tr:nth-child(4),tbody tr:hover{background:#d6ebe3}select{font:inherit;padding:8px;border:1px solid #8a9e97;border-radius:4px;background:white;color:#163d40;margin:4px 3px 12px 0;max-width:100%}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(253px,100%),1fr));gap:12px}article,details{background:#fff;padding:17px;border-top:3px solid #508b80}article p{margin:6px 0;font-size:15px}details{margin-top:20px}summary{cursor:pointer;color:#143d3d;font-weight:650}svg{width:100%;background:#fff}a{color:#096459}footer{margin:32px 0;color:#415655} @media print{header{background:white;color:#163d40}article,tr{break-inside:avoid}.grid{display:block}details{display:block}select{display:none}}</style>
<header><main><small>PERSEO ETF　 /　 J15 + J15b　 /　 23 DIC 2026</small><h1>Lo stop spiega il guadagno. Un mese ne cambia il segno.</h1><p>Sul catalogo TR prudente, il CAGR simulato di J15 arriva al 59,26% contro il 49,71% di UNICA. Nei 90 panieri X resta davanti. La verifica statistica lascia aperta la scelta.</p></main></header><main>
<h2>Quale strategia regge meglio?</h2><p>Simulazioni dal 2 gennaio 2024 al 2 novembre 2026. La tabella iniziale mostra le mediane sui 90 panieri TR. Seleziona un altro conto o scenario per confrontare i risultati.</p>
<select aria-label="Conto" id="book"><option value="aperturaP">TR · P prudente 1%</option><option value="aperturaL">TR · L 5%</option><option value="replicaP">TR · P barra completa</option><option value="replicaL">TR · L barra completa</option><option value="USAD2">USA · D2</option><option value="EUD2">EU · D2</option></select>
<select aria-label="Campione" id="sample"><option value="panieri">90 panieri</option><option value="catalogo">Catalogo intero</option></select>
<select aria-label="Scenario" id="sc"><option value="base">Base</option><option value="costo">30 punti base</option><option value="ritardo">Ritardo di un’apertura</option><option value="congiunto">Stress congiunto</option></select>
<div class="wrap"><table><thead><tr><th>Strategia</th><th>CAGR</th><th>Calo max</th><th>Supera UNICA</th><th>Ordini</th><th>Sharpe</th></tr></thead><tbody id="results">@@ROWS</tbody></table></div>
<p><small>L09–L14 applicano il singolo cambiamento a UNICA. Le righe «senza» rimuovono quel cambiamento da J15. I panieri si sovrappongono. Il calo massimo è misurato alle aperture. I filtri agiscono solo sulla tabella.</small></p>
<h2>Quanto pesa febbraio 2026</h2><p>J15 guadagna il 22,41% mentre UNICA perde lo 0,77%. Sul catalogo TR P la crescita relativa annualizzata di J15 passa a −1,25% escludendo febbraio e a −2,90% escludendo i tre mesi migliori. In quest’ultimo caso restano avanti solo 2 panieri su 90.</p>
<svg viewBox="0 0 740 248" role="img" aria-label="Differenza mensile di crescita logaritmica J15 meno UNICA, picco a febbraio 2026"><path stroke="#b8c5c6" d="M10 172H730 M261 14V215 M513 14V215"/>@@BARS<g font-size="16" fill="#163d40"><text x="15" y="24">J15 meno UNICA · punti log mensili</text><text x="528" y="23">Feb 2026  +20,99</text><text x="15" y="234">2024</text><text x="268" y="234">2025</text><text x="522" y="234">2026</text></g></svg>
<p>J15 supera X in 17 panieri su 90. Rispetto a UNICA il guadagno è di 9,55 punti di CAGR sull’intero catalogo. La banda simultanea diagnostica al 95% da blocchi di tre mesi va da −26,54 a +45,64 punti. Il campione è troppo breve per stabilire la superiorità di J15.</p>
<h2>Le probabilità migliorano, il segno rimane incerto</h2>
<p>Su F7, la prima combinazione peggiora la previsione. Conservando l’ampiezza B, la variante esplorativa J15b riduce il Brier a tre classi del 4,69% rispetto alla base. L’accuratezza bilanciata tra i movimenti forti è del 49,37%. Usare la previsione per cambiare titolo sarebbe prematuro.</p>
<div class="wrap"><table><thead><tr><th>Brier · meno è meglio</th><th>TR</th><th>USA</th><th>EU</th></tr></thead><tbody><tr><td>Base B × frequenza</td><td>0,54897</td><td>0,63049</td><td>0,61357</td></tr><tr><td>J15</td><td>0,58802</td><td>0,70855</td><td>0,61785</td></tr><tr><td>B × C mensile</td><td>0,52772</td><td>0,62038</td><td>0,60751</td></tr><tr><td>J15b</td><td>0,52325</td><td>0,62071</td><td>0,60830</td></tr></tbody></table></div>
<h2>Le 15 decisioni di ricerca</h2><div class="grid">@@LAYER</div>
<h2>Cosa verificare su dati nuovi</h2><p>Conservare UNICA, ORIG e F7. Confrontare X e gli interventi isolati L12 e L13. Per la previsione, confrontare J15b con B × C sui titolari effettivi. Deposito prima dell’apertura, composizioni storiche, dati intraday e riscontro indipendente.</p>
<details><summary>Metodo, controlli e risultati completi</summary>@@DETAILS</details>
<footer>Ricerca storica su cataloghi ricostruiti, prima delle imposte. I rendimenti simulati non dimostrano eseguibilità o rendimento futuro. <a href="https://github.com/AM1975MA/Test/blob/dbc2d06123b1a0b8f10c62c543eb90748f685bd2/research/perseo_20261124/et/j15/PIANO.md">Piano J15</a> · <a href="https://github.com/AM1975MA/Test/blob/40da5352fdb451f7590ee45d85ad103995b47c10/research/perseo_20261124/et/j15/PIANO_B.md">Estensione</a></footer></main>
<script>const dataset=@@DATA,el=id=>document.getElementById(id),nf=(x,n=2)=>x.toLocaleString('it-IT',{minimumFractionDigits:n,maximumFractionDigits:n});
function update(){const cat=el('sample').value==='catalogo';el('results').innerHTML=dataset.filter(a=>(a.area==='TR'?a.metodo+a.conto:a.area+a.conto)===el('book').value&&a.tipo===el('sample').value&&a.scenario===el('sc').value).map(a=>'<tr><td>'+a.modello.replace('senza','senza L')+'</td><td>'+nf(100*a.cagr)+'%</td><td>'+nf(100*a.dd)+'%</td><td>'+(a.modello==='UNICA'?'—':cat?(a.pari?'Pari':a.vince?'Sì':'No'):a.vince+' / 90')+'</td><td>'+nf(a.ordini,a.ordini%1?1:0)+'</td><td>'+nf(a.sharpe)+'</td></tr>').join('')}
document.querySelectorAll('select').forEach(e=>e.onchange=update);update()</script></html>"""
details=''.join('<p>'+escape(v.replace('**',''))+'</p>' for v in (d/'README.md').read_text().split('\n\n') if not v.startswith(('|','# Perseo','- ')))
data=data['area metodo conto scenario tipo modello cagr dd vince pari ordini sharpe'.split()].to_json(orient='records')
Path('../Perseo_J15.html').write_text(body.replace('@@ROWS',rows).replace('@@BARS',bars).replace('@@LAYER',layer).replace('@@DATA',data).replace('@@DETAILS',details).replace('dal 8,23','dall’8,23'))
