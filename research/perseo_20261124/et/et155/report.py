from pathlib import Path
import pandas as pd
def read(n):return pd.read_csv('et155/'+n+'.csv')
r=read('results')
s=read('sensitivity')
d=read('decisions')
a=read('audit')
def f(v,k=2):return f'{v:.{k}f}'.replace('.',',')
def table(h,rows):
    return '<div><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in h.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
out="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · ET155</title><style>
body{max-width:1070px;margin:auto;padding:4%;font:16px/1.5 system-ui;color:#172e43}h1{line-height:1.13;font-size:2.4rem}h2{margin-top:2em}b,h2{color:#006755}div{overflow:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:14px}td,th{padding:.49rem;text-align:right;white-space:nowrap}td:first-child,th:first-child{text-align:left}th{background:#18354a;color:white}tr:nth-child(even){background:#eff6f6}aside{background:#e2f4ef;padding:1rem}small{letter-spacing:.07em}@media print{body{padding:0}table{font-size:10px}td,th{padding:.25rem}h2{break-after:avoid}div{overflow:visible}tr{break-inside:avoid}}</style>
<small>PERSEO / ETF &nbsp; · &nbsp; ET155 A–E &nbsp; · &nbsp; 19 DICEMBRE 2026</small>
<h1>Il costo di ridurre una posizione vincente</h1>
<aside><b>UNICA resta il riferimento.</b> La regola graduale è intervenuta 40 volte. In 27 casi il capitale alla decisione successiva è diminuito rispetto a UNICA. Tutti e sette i rialzi di almeno l’8% penalizzati hanno superato il 90° percentile previsto. Negli USA i dimezzamenti di UNG e PPLT spiegano l’80,5% delle opportunità perse.</aside>
<h2>E · Conti continui con i costi operativi</h2>
<p>34 piani da gennaio 2024 a ottobre 2026, valutazione fino alla prima apertura di novembre. Il caso è la media ponderata delle metriche di 128 estrazioni per mercato e variante. Investito indica l’esposizione media effettiva. DD è il massimo drawdown giornaliero. Costo e beneficio sono in punti di capitale dei singoli piani.</p>"""
names={'grad':'Graduale','halve':'Dimezzamento','exclude':'Esclusione','UNICA':'UNICA'}
for rule in ['grad','halve','exclude']:
    rows=[]
    for _,v in r.iterrows():
        if v.rule not in ('UNICA',rule) or v['sample']=='random':continue
        name={'native':'UNICA','balanced':'Caso','model':names[rule]}[v['sample']]
        rows.append([v.m,name,int(v.n),f(100*v.invested),f(v.cagr),f(v.dd),f(v.missed),f(v.saved),f(v.harm)])
    out+='<h3>'+names[rule]+'</h3>'+table('Paniere|Metodo|Interventi|Investito %|CAGR %|DD %|Costo|Beneficio|Dannosi',rows)
out+="""<p>Ogni riduzione è simulata anche separatamente dallo stesso stato di UNICA fino alla successiva decisione nativa. Il costo somma i differenziali sfavorevoli rispetto al mantenimento, il beneficio quelli favorevoli. UNICA ha costo zero per definizione. Queste somme hanno basi diverse e non sono rendimenti composti. I conteggi medi dei controlli possono essere frazionari.</p>
<h3>Europa · Due decisioni spiegano la riduzione del drawdown</h3>
<p>La regola graduale supera il caso europeo di 3,04 punti annui con esposizione media dell’81,75%. Rispetto a UNICA il CAGR è quasi invariato e il drawdown migliora di 4,42 punti. In USA si perdono 15,14 punti di CAGR rispetto a UNICA. In TR il vantaggio di 0,14 punti sul caso si accompagna a un drawdown peggiore di 2,36 punti.</p>
<p>Verifica esplorativa successiva. Togliendo a turno ciascuno dei 13 interventi europei, il drawdown peggiore è −17,02%. Ripristinando insieme le quote UNICA del 3 giugno e del 1° luglio 2024 il CAGR scende al 25,56% e il drawdown torna a −18,90%. Il minimo cade sempre il 5 agosto 2024. Il vantaggio dipende da un solo episodio di mercato. Le prove di esclusione non sono a esposizione costante.</p>
<h3>Rendimenti per anno civile (%)</h3><p>Il 2026 è parziale. Tutti i conti mantengono lo stesso calendario per mercato.</p>"""
out+=table('Paniere|Anno|UNICA|Graduale|Dimezzamento|Esclusione',[[v.m,int(v.year),*[f(getattr(v,k)) for k in ['UNICA','grad','halve','exclude']]] for v in read('years').itertuples()])
out+='<h3>Controlli e sensibilità</h3>'
out+=table('Paniere|Regola|Caso superiore /128|CAGR casuale P05–P95 %|N effettivo|UNICA scalata CAGR %|DD scalato %',[[v.m,names[v.rule],v.higher_cagr,f(v.p05)+' – '+f(v.p95),f(v.effective,1),f(v.scaled_cagr),f(v.scaled_dd)] for v in s.itertuples()])
out+="""<p>Conteggi e percentili provengono dai sorteggi grezzi. Stesso numero e tipo di riduzioni e pesi rimossi entro gruppi compatibili. Le medie della prima sezione usano pesi a massima entropia calcolati a posteriori per uguagliare l’esposizione media effettiva, con calendari giornalieri diversi. N effettivo è l’inverso della somma dei quadrati dei pesi. UNICA scalata applica ai rendimenti giornalieri il rapporto delle esposizioni medie, senza costi aggiuntivi. È solo una verifica di sensibilità.</p>
<h2>A · Tag per impatto sul capitale</h2>
<p>58.030 ETF-piano idonei P01 dal 2022. Nel test 37.519 previsioni con 37.081 esiti disponibili. Mancano 3 esiti EU e 435 TR. Per ogni ETF si applica ciascun peso del piano al rendimento lordo tra le aperture di due eventi nativi. Le simulazioni di peso sullo stesso ETF sono correlate. Sulle posizioni UNICA si usa il peso assegnato. Restano invariate 10 posizioni senza corrispondenza P01, di cui 9 USA e una TR.</p>"""
def group(v):return [v.m,'Idonei' if v.scope=='all' else 'UNICA',v.observed]
out+=table('Paniere|Campione|Esiti|Pesi applicati|≤ −1 pt|Tra −1 e 0|Da 0 a <1|≥ +1 pt',[group(v)+[v.slots,v.tag0,v.tag1,v.tag2,v.tag3] for v in a.itertuples()])
out+="""<h2>B · Errori di direzione ponderati</h2><p>Quota del contributo assoluto complessivo associata a previsioni di segno errato. Un valore inferiore è preferibile. La seconda logistica pesa gli esempi per contributo assoluto, sommando tutti i pesi del piano per ogni ETF. L’AUC misura l’ordinamento delle perdite, con riferimento casuale 0,5.</p>"""
out+=table('Paniere|Campione|Esiti|Errore uniforme %|Errore ponderato %|AUC uniforme|AUC ponderata',[group(v)+[f(v.plainError),f(v.riskError),f(v.plainAuc,3),f(v.riskAuc,3)] for v in a.itertuples()])
out+="""<h2>C · Previsione della distribuzione</h2><p>Perdita media dei quantili al 10°, 50° e 90° percentile in punti percentuali, con valori inferiori preferibili. Copertura attesa dell’intervallo centrale pari all’80%. I sei incroci tra quantili TR sono stati riordinati prima della decisione.</p>"""
out+=table('Paniere|Campione|Esiti|Quantili storici|Modello|Copertura %',[group(v)+[f(100*v.h,3),f(100*v.q,3),f(100*v.coverage,1)] for v in a.itertuples()])
out+="""<h2>D · Tutti gli interventi della regola graduale</h2>
<p>Se il punteggio di perdita ponderato supera il 50% e la mediana è negativa, si riduce la posizione con maggiore perdita mediana ponderata. Da un punto di capitale previsto si esclude, altrimenti si dimezza. La quota liberata resta liquida fino alla successiva decisione nativa. Solo due esclusioni, entrambe in EU. Il modello non usa direttamente il limite superiore come protezione. Effetto negativo indica il costo netto isolato D2 rispetto a mantenere.</p>"""
out+=table('Paniere|Piano|ETF|Peso %|Riduzione %|Q50 %|Q90 %|Rendimento %|Effetto (pt)',[[v.m,v.date,v.ticker,f(100*v.weight),int(100*v.grad),f(100*v.q50),f(100*v.q90),f(100*v.ret),f(v.delta,3)] for v in read('actions').itertuples()])
out+="""<p><b>Verifiche.</b> Walk forward cumulativo dal 2022, normalizzazione sul passato, solo esiti conclusi prima della decisione. D2, costi di 15 punti base per lato più una unità per ordine, altri layer congelati. I controlli delle tre varianti usano gli stessi sorteggi di date. I percorsi coincidenti sono riutilizzati. Storico già esaminato, nessuna conferma su nuove date.</p></html>"""
Path('Perseo_ET155.html').write_text(out)
