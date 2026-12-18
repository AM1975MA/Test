import pandas as pd,numpy as np
from pathlib import Path
p=Path('et151')
r=pd.read_csv(p/'returns.csv.gz')
s=pd.read_csv(p/'cagr.csv').set_index(['m','model'])
for key in ['net','gross','stress']:
 a=r.groupby(['m','model'])[key].apply(lambda x:np.expm1(np.log1p(x).mean()*12))
 assert np.allclose(a,s[key],atol=1e-10)
main='137C.all 137C.R 137C.R2 137C.I2 138.P 139.C 140.J 141.H 142.full 143.EN 144.D 145.D 146.omega 147s.avg_ret 148.h5 149.full 150.joint 151.two'.split()
def pct(v):return ('%.2f%%'%(v*100)).replace('.',',') if pd.notna(v) else '—'
mk=['USA','EU','TR']
def table(a):
 return a[mk].map(pct).to_html(border=0)
five=pd.read_csv(p/'five.csv')
ctrl=pd.read_csv(p/'random.csv').groupby(['control','m']).gross.median().unstack()
x=s.gross.unstack(0)
body="""<!DOCTYPE html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo | CAGR ET137C–151</title>
<style>body{margin:auto;padding:3vw;max-width:1060px;background:#f6f8fa;color:#193448;font:16px/1.48 system-ui}h1{font-size:clamp(28px,5vw,47px);letter-spacing:-.04em;margin:.2em 0}h2{margin-top:1.6em}article{padding:18px 22px;border-left:5px solid #168773;background:#e1f4ef}table{width:100%;border-collapse:collapse;font:14px system-ui;font-variant-numeric:tabular-nums;background:white}td,th{padding:9px;text-align:right}th:first-child,td:first-child{text-align:left}tr:nth-child(even){background:#edf2f6}thead{background:#193448;color:white;position:sticky;top:0}section{overflow:auto;max-height:70vh}input,select{padding:10px;margin:6px;border:1px solid #93a6b0;border-radius:4px}small{color:#17695e;font-weight:bold}p{max-width:88ch}#detail th{cursor:pointer}summary{cursor:pointer}tr:hover{background:#dbefe7;color:#193448}</style>
<small>PERSEO &nbsp; / &nbsp; RICERCA ETF &nbsp; / &nbsp; 18 DICEMBRE 2026</small><h1>CAGR dei modelli ET137C–151</h1>
<p>33 mesi da gennaio 2024 all'apertura di ottobre 2026. Rendimenti annualizzati in USD per USA e in EUR per EU e Trade Republic (TR). Simulazioni diagnostiche sullo storico già usato. Nessuna modifica a UNICA.</p>
<article><b>Il confronto dipende dalla regola di investimento.</b> I2 e R2 tengono due titoli. Le graduatorie usano il primo decile del proprio universo. Le previsioni di maggioranza alternano i dieci R e la liquidità. Gli avvisi discreti selezionano i titoli con almeno un tag di rialzo e nessun tag di ribasso. Il numero di posizioni e il rischio variano.</article>
<h2>CAGR lordo mensile annualizzato</h2><p>Una selezione per ciclo, inclusi i controlli. I2 indica i primi due secondo ORIG fra i dieci R. La tabella completa è più sotto.</p>"""+table(x.loc[main])+"""
<h2>Confronto con il caso</h2><p>Mediana del CAGR lordo di 1.000 percorsi per controllo e mercato. U estrae dieci idonei, H dieci titoli con profilo simile a R, P due fra i dieci R.</p>"""+table(ctrl)+"""
<h2>Orizzonte di cinque sedute</h2><p>CAGR dopo 10 punti base per lato, con cinque quote iniziali indipendenti e ingressi sfalsati. Acquisto all'apertura successiva e vendita alla quinta chiusura. Ogni quota reinveste alla successiva apertura. Sono inclusi solo cicli interi nello stesso intervallo. Il modello 151.two combina probabilità di movimento e direzione.</p>"""+table(five.pivot(index='model',columns='market',values='net'))+"""
<h2>Tutti i CAGR mensili annualizzati</h2><p>2.486 simulazioni mercato-variante. I codici corrispondono agli esperimenti. Sono inclusi indicatori singoli, controlli, combinazioni fisse e prove di esclusione. Una riga non equivale a una strategia indipendente. Seleziona un'intestazione per ordinare.</p>
<p>Il costo ipotizzato è 0,10% del controvalore per lato, incluse entrata e uscita. Il calo massimo è lordo e misurato a fine intervallo. Mesi indica quelli investiti su 33. Peso mancante è la quota media priva di rendimento osservabile, valorizzata a zero rendimento nel caso base e a −10% nello stress lordo. Sono mancanti 3 ETF-mese in EU e 397 in TR. Nessun reintegro.</p>
<input id="search" placeholder="Cerca es. 151.two" aria-label="Modello"><select id="mkt" aria-label="Mercato"><option value="">Tutti i mercati</option><option>USA</option><option>EU</option><option>TR</option></select><b id="count"></b><section>"""
d=s.reset_index()[['model','m','gross','net','stress','drawdown','months','positions','missing_weight']]
for k in ['gross','net','stress','drawdown','missing_weight']:d[k]=d[k].map(pct)
d.months=d.months.astype(int);d.positions=d.positions.map(lambda a:('%.1f'%a).replace('.',','))
d.columns=['Modello','Area','Lordo','Con costi','Stress','Calo max','Mesi','N. medio','Peso mancante']
body+=d.to_html(index=False,table_id='detail',border=0)+"""</section><p>Fonte interna Perseo Q, piani P01 e previsioni bloccate ET137C–151. Nessuna imposta o slippage aggiuntivo. Disponibilità storica dei titoli e rettifiche dei prezzi da verificare.</p>
<script>const tab=document.querySelector('#detail'),list=[...tab.tBodies[0].rows],q=document.querySelector('#search'),mk=document.querySelector('#mkt');function update(){let n=0;for(let r of list){r.hidden=!r.cells[0].innerText.toLowerCase().includes(q.value.toLowerCase())||(mk.value&&mk.value!==r.cells[1].innerText);if(!r.hidden)n++}document.querySelector('#count').textContent=n+' righe'}q.oninput=mk.onchange=update;update();let last=-1,sign=1;[...tab.tHead.rows[0].cells].forEach((el,i)=>el.onclick=()=>{sign=last===i?-sign:-1;last=i;const get=r=>r.cells[i].textContent.replace(',','.');list.sort((a,b)=>sign*(i<2?get(a).localeCompare(get(b)):parseFloat(get(a))-parseFloat(get(b))));tab.tBodies[0].append(...list)})</script></html>"""
Path('Perseo_ET151_CAGR.html').write_text(body.replace('CAGR lordo mensile annualizzato','CAGR lordo con ribilanciamento mensile').replace('Tutti i CAGR mensili annualizzati','Tutti i CAGR con ribilanciamento mensile'))
print(x.loc[main,mk].map(pct))
