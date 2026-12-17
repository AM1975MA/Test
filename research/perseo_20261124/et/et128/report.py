from pathlib import Path
import pandas as pd,html
P=Path('et128');D=P/'out'
a,e=[pd.read_csv(D/(k+'.csv')) for k in ('all','events')]
assert len(a)==147 and len(e)==75
names={'plan':{'UNICA':'UNICA','PO_equal':'PO 50/50','OO_equal':'OO 50/50','VO_equal':'VO 50/50','PO_mv':'PO minima varianza'},
'stop':{'fixed':'Fisso 5,5%','vol':'Volatilità','tail':'Quantile','wide':'Fisso 8%','off':'Disattivato'},
'reentry':{'shock':'SHOCK_DEPTH','lock':'LOCK1'},'scenario':{'base':'Base','cost':'Costi doppi','lag':'Ritardo','joint':'Congiunto'}}
a=a.replace(names);e=e.replace(names)
labels=['Paniere','ID','Piano','Stop','Rientro','Scenario','Ordini','Stop eseguiti','Rientri','Commissioni in valuta','Rotazione annua in multipli','Investito medio %','Ribilanciamenti bloccati','Posizioni con apertura assente sommate per seduta','Errore di saldo massimo','CAGR dal 2024 %','Media peggiori 3 mesi %','Capitale iniziale','Capitale finale','CAGR %','Calo massimo %','Sedute consecutive sotto il massimo','Volatilità annua %','Commissioni medie mensili pb','Delta CAGR pp','Delta calo pp','Delta volatilità pp','Delta peggiori 3 mesi pp','Delta log medio mensile pb','Mesi migliori del fisso','Delta log cumulato senza i 3 mesi migliori ×100','Delta CAGR dal 2024 pp']
a.set_axis(labels,axis=1).to_csv(P/'Perseo_ET128_conti.csv',sep=';',decimal=',',float_format='%.10g',index=False,encoding='utf-8-sig')
def fmt(x):
    if pd.isna(x):return '—'
    return ('%.2f'%x).replace('.',',') if isinstance(x,float) else html.escape(str(x))
def table(df,cols,labels,ident):
    body='<div class="scroll"><table id="'+ident+'"><thead><tr>'+''.join('<th>'+v+'</th>' for v in labels)+'</tr></thead><tbody>'
    for r in df.itertuples():
        css={'Fisso 5,5%':'ref','Volatilità':'vol','Quantile':'tail'}.get(r.stop,'')
        body+='<tr class="'+css+'">'+''.join('<td>'+fmt(getattr(r,k))+'</td>' for k in cols)+'</tr>'
    return body+'</tbody></table></div>'
page="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET128 · Stop adattivi</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#173044;background:#f4f6f7;font:16px/1.49 system-ui,sans-serif}
header{background:#102e40;color:white}header>div,main{max-width:1120px;margin:auto;padding:22px}header b{font-size:13px;letter-spacing:2px;color:#99dfce}header p{max-width:850px;color:#e3f2f1}h1{font-size:clamp(25px,4vw,36px);line-height:1.15;max-width:850px}h2{font-size:20px;margin:21px 0 7px}p{max-width:935px;margin:9px 0 15px}article{background:white;border:1px solid #d6e0e0;border-radius:12px;padding:12px 18px;margin:15px 0}article h2{margin-top:5px}
.scroll{overflow:auto}table{width:100%;font-size:14px;border-collapse:collapse;white-space:nowrap; font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px;border-bottom:1px solid #dae5e7}th:first-child,td:first-child{text-align:left}th{background:#e5efee}tr.ref{background:#edf1fb}tr.vol{background:#def5ec}tr.tail{background:#fff5da}aside{background:#e3f3ee;border-left:4px solid #11715b;padding:15px 20px}a{color:#05635b}select{color:#173444;background:white;border:1px solid #bdd1d4;border-radius:5px;padding:8px;font-size:15px}label{display:flex;flex-direction:column;gap:3px;font-size:13px}nav{display:flex;flex-wrap:wrap;gap:12px;margin:12px 0}.note{font-size:14px;color:#496675}summary{cursor:pointer;font-weight:bold;padding:10px 0}details{margin-top:12px} @media(max-width:600px){main,header>div{padding:14px}article{padding:9px}td,th{padding:6px;font-size:13px}} @media print{body{background:white}header{color:#153247;background:white}header p,header b{color:#173444}nav{display:none}.scroll{overflow:visible}table{font-size:10px}}
</style>
<header><div><b>PERSEO &nbsp; / &nbsp; ET128 &nbsp; · &nbsp; 18 DIC 2026</b><h1>Quanto costa uscire troppo presto?</h1><p>147 simulazioni con identici piani di selezione e di peso per ogni confronto. Gennaio 2022 – ottobre 2026, saldo all’apertura successiva. USA in USD, EU e Trade Republic in EUR.</p></div></header>
<main><aside><b>La soglia basata sulla volatilità merita ulteriori verifiche.</b> Su UNICA riduce il numero di vendite e migliora la crescita nei tre panieri. Peggiorano alcuni mesi di forte perdita. Nessun vantaggio supera tutti i criteri sui tre mercati. Il riferimento resta invariato.</aside>
<article><h2>1. Stessi ETF e pesi di UNICA</h2><p>In blu lo stop originale, in verde la soglia di tre deviazioni standard a 63 sedute e in giallo il 97,5° percentile delle discese dalla chiusura precedente al minimo su 126 sedute. Entrambe le soglie adattive sono limitate fra il 5,5% e il 12%. Scorri le tabelle lateralmente per vedere tutte le misure.</p>"""
page+=table(a.query("plan=='UNICA' and scenario=='Base' and reentry=='SHOCK_DEPTH'"),'market stop cagr dd vol worst3 stops reentries invested fee_bp'.split(),['Paniere','Regola','CAGR %','Calo max %','Vol. %','3 peggiori %','Stop','Rientri','Investito %','Costi pb/mese'],'unica')
page+='''<p class="note">La colonna dei tre mesi peggiori riporta il rendimento medio di quei mesi. Il conteggio dei rientri può comprendere uscite avvenute prima del 2022. Disattivare lo stop rapido lascia attivi gli altri vincoli.</p></article>
<article><h2>2. Cosa succede cinque sedute dopo una vendita?</h2><p>Su ogni uscita di UNICA al 5,5% ho provato la soglia di volatilità mantenendo la stessa posizione iniziale. Il saldo è il valore aggiunto medio rispetto al fisso in punti base della posizione, inclusa la commissione di vendita. Un punto base equivale a 0,01 punti percentuali.</p>'''
page+=table(e.query("plan=='UNICA' and stop=='Volatilità'"),'market events valid avoided skipped_good skipped_bad from_skips_bp from_later_bp delta_bp'.split(),['Paniere','Scatti','Valutabili','Vendite evitate','Utili','Dannose','Da attese (pb)','Da vendite più basse (pb)','Saldo (pb)'],'exits')
page+='''<p class="note">Utili e dannose si riferiscono alle vendite evitate. I contributi sono divisi per tutti gli eventi valutabili. Gli eventi possono sovrapporsi. La verifica locale esclude gli altri ordini e il rientro. Nei conti completi ogni decisione cambia lo stato successivo.</p></article>
<article><h2>3. Il caso TR con rosa ET90 e selettore ORIG</h2><p>Con pesi uguali lo stop di volatilità porta il CAGR dal 52,45% al 76,69%, con volatilità annua dal 37,74% al 45,04%. Senza stop rapido il CAGR è 77,73%. Il ritardo di una seduta porta il calo massimo dello stop adattivo al 48,89%, peggio di 11,60 punti rispetto al fisso nello stesso scenario.</p><p>Pareggiando a posteriori la volatilità di UNICA, il CAGR della variante adattiva scende al 42,11%, contro il 43,69% del riferimento. La verifica usa la volatilità dell’intero periodo, cassa a rendimento zero e nessuna nuova spesa di ripartizione. Serve solo a spiegare quanto pesa il rischio.</p></article>
<h2>Esplora i conti</h2><p>La prima lettera indica il metodo per la rosa e la seconda quello per i due posti. P usa ET90, O la graduatoria originale, V la volatilità. Le differenze sono rispetto al 5,5% con stesso piano, rientro e scenario. Un valore positivo nella variazione del calo indica una perdita minore.</p><nav>'''
cols=['market','plan','stop','reentry','scenario'];keys=['Paniere','Piano','Stop','Rientro','Scenario']
for col,k in zip(cols,keys):
    page+='<label>'+k+'<select><option value="">Tutti</option>'+''.join('<option>'+v+'</option>' for v in a[col].unique())+'</select></label>'
page+='</nav><p id="count">147 conti</p>'
page+=table(a,cols+'cagr dcagr dd ddd vol worst3 stops fee_bp invested cagr24 final'.split(),keys+['CAGR %','Δ CAGR pp','Calo %','Δ calo pp','Vol. %','3 peggiori %','Stop','Costi pb/mese','Investito %','CAGR dal 2024 %','Saldo finale'],'runs')
page+='''<details><summary>Metodo, incertezza e replica</summary><p>Si usano prezzi simulati D2. La vendita avviene al minore fra la soglia e l’apertura se scatta lo stop. Per la volatilità occorrono 50 rendimenti validi e per il quantile 100 osservazioni valide. Altrimenti si applica il 5,5%. Il costo base è 15 punti base per lato più un’unità monetaria a ordine. Gli stress raddoppiano la parte proporzionale, ritardano di una seduta o combinano i due effetti aggiungendo 10 punti base agli stop.</p><p>SHOCK_DEPTH regola il rientro in funzione della profondità della caduta e dei segnali. LOCK1 consente il rientro dalla seconda seduta successiva, compatibilmente con gli altri vincoli. Le 42 differenze in rendimento logaritmico mensile hanno intervalli simultanei al 95% che includono zero. 12.000 ricampionamenti per blocchi di 3, 6 e 12 mesi. Il campione è stato esaminato in precedenza. Nessuna validazione prospettica.</p></details>
<p><a href="https://github.com/AM1975MA/Test/tree/86fd325f788b3c0662d243912c369f81900e29e8/research/perseo_20261124/et/et128">Codice, eventi e saldi congelati su GitHub</a></p></main>
<script>
const sels=[...document.querySelectorAll('select')],runs=[...document.querySelectorAll('#runs tbody tr')];
function show(){let n=0;for(let r of runs){r.hidden=!sels.every((s,i)=>!s.value||s.value===r.cells[i].textContent);if(!r.hidden)n++}document.getElementById('count').textContent=n?n+' conti':'Nessun conto con questi filtri'}
sels.forEach(s=>s.onchange=show);show()
</script></html>'''
(P/'Perseo_ET128.html').write_text(page)
