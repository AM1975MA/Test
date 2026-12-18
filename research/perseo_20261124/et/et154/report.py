from pathlib import Path
import pandas as pd
def read(n):return pd.read_csv('et154/'+n+'.csv')
r=read('results')
s=read('sensitivity')
d=read('decisions')
a=read('metrics')
def f(v,k=2):return f'{v:.{k}f}'.replace('.',',')
def table(h,rows):
    return '<div><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in h.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
out="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · ET154</title><style>
body{max-width:1050px;margin:auto;padding:4%;font:16px/1.5 system-ui;color:#172e43}h1{line-height:1.12;font-size:2.5rem}h2{margin-top:2em}b,h2{color:#006755}div{overflow:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:14px}td,th{padding:.49rem;text-align:right;white-space:nowrap}td:first-child,th:first-child{text-align:left}th{background:#18354a;color:white}tr:nth-child(even){background:#eff6f6}aside{background:#e2f4ef;padding:1rem}small{letter-spacing:.07em}@media print{body{padding:0}table{font-size:10px}td,th{padding:.25rem}h2{break-after:avoid}div{break-inside:avoid}}</style>
<small>PERSEO / ETF &nbsp; · &nbsp; ET154 A–E &nbsp; · &nbsp; 19 DICEMBRE 2026</small>
<h1>Quanto costa escludere un ETF scelto da UNICA?</h1>
<aside><b>UNICA resta il riferimento.</b> Il filtro protetto ha escluso sette posizioni. Cinque esclusioni hanno ridotto il capitale al piano successivo. Nessuna riguardava un rialzo di almeno l’8%. La difesa dei grandi rialzi lascia scoperti guadagni inferiori alla soglia ma importanti per il conto.</aside>
<h2>E · Conti continui con i costi operativi</h2>
<p>34 piani mensili da gennaio 2024 a ottobre 2026, valutazione fino alla prima apertura di novembre. Il caso è la media ponderata dei risultati di 128 estrazioni per mercato e variante. La quota investita è l’esposizione media effettiva. DD indica il massimo drawdown giornaliero. Costo e beneficio sono in punti di capitale dei singoli piani.</p>"""
for rule,title in [('guard','Con protezione dei grandi rialzi'),('free','Senza protezione')]:
    rows=[]
    for t in r.iterrows():
        v=t[1]
        if v.rule not in ('UNICA',rule) or v['sample']=='random':continue
        name={'native':'UNICA','balanced':'Caso','model':'ET154'}[v['sample']]
        rows.append([v.m,name,int(v.n),f(100*v.invested),f(v.cagr),f(v.dd),f(v.missed),f(v.saved),f(v.harm)])
    out+='<h3>'+title+'</h3>'+table('Paniere|Metodo|Interventi|Investito %|CAGR %|DD %|Costo|Beneficio|Dannosi',rows)
out+="""<p>Ogni intervento è simulato anche separatamente dallo stesso stato di UNICA fino alla successiva decisione nativa. Il costo somma i mancati guadagni rispetto a mantenere la quota, il beneficio somma le perdite evitate. Gli zeri di UNICA sono per definizione. Queste somme hanno basi diverse e non sono rendimenti composti. I conteggi medi dei controlli possono essere frazionari.</p>
<h2>D · Le sette esclusioni del modello protetto</h2>"""
out+=table('Paniere|Piano|ETF|Peso %|Rendimento ETF %|Vantaggio previsto (pt)|Effetto reale (pt)',[[v.m,v.date,v.ticker,f(100*v.weight),f(100*v.ret),f(100*v.predVeto,3),f(100*v.veto,3)] for v in d[d.guard>0].itertuples()])
out+="""<p>Rendimento lordo dell’ETF tra le due aperture. L’effetto reale include le regole del conto. Il segno negativo indica un’opportunità persa. Senza protezione gli interventi salgono a 26 e colpiscono tre grandi vincitori. Cambia anche il numero di decisioni, quindi il confronto diretto fra varianti non isola la qualità della selezione.</p>
<h2>A–C · Dall’universo alle scelte di UNICA</h2>
<p>58.030 osservazioni ETF-piano idonee P01 dal 2022. Nel test, 37.519 previsioni e 37.081 esiti disponibili. Mancano 3 esiti EU e 435 TR. Le quattro classi contano 568 perdite di almeno l’8%, 13.916 altre perdite, 21.075 rendimenti tra zero incluso e +8% escluso e 1.522 grandi rialzi. L’intervallo termina al successivo evento nativo e può durare meno di un mese.</p>"""
out+=table('Paniere|Campione|Esiti|Accuratezza A %|AUC rialzi ≥8%|Protetti|Rialzi protetti|AUC segno|Errore C (pt)|Errore media (pt)',[[v.m,'Idonei' if v.scope=='all' else 'UNICA',v.n,f(100*v.accuracy,1),f(v.winner_auc,3),v.protected,str(v.caught)+' / '+str(v.winner),f(v.sign_auc,3),f(v.mae*100,3),f(v.base_mae*100,3)] for v in a.itertuples()])
out+="""<p>A usa una logistica a quattro classi. B stima separatamente la probabilità di grande rialzo e protegge il quarto superiore per data e mercato. L’AUC misura la qualità dell’ordinamento, con 0,5 come riferimento casuale. Fra le posizioni UNICA coperte protegge 123 su 191 e intercetta 24 grandi rialzi su 34. Nove posizioni XSD USA e una IE00B77D4428 TR senza corrispondenza P01 restano invariate.</p>
<p>C combina la probabilità di rendimento non negativo e due regressioni ridge sulle ampiezze condizionate. L’errore assoluto medio supera quello della media storica in ogni paniere. D stima con due ridge i vantaggi di dimezzare o escludere rispetto a mantenere. Usa 690 simulazioni isolate su 345 posizioni storiche, con almeno 12 posizioni mature dotate di previsioni precedenti per addestrare la decisione. Massimo un intervento per piano, vantaggio previsto sopra 0,10 punti, quota liberata in liquidità.</p>
<h2>Quanto dipende dall’esposizione?</h2>"""
out+=table('Paniere|Protezione|CAGR distinti|Caso superiore /128|CAGR casuale P05–P95 %|UNICA scalata CAGR %|DD scalato %',[[v.m,'Sì' if v.rule=='guard' else 'No',v.distinct,v.higher_cagr,f(v.p05)+' – '+f(v.p95),f(v.scaled_cagr),f(v.scaled_dd)] for v in s.itertuples()])
out+="""<p>Conteggi e percentili si riferiscono ai sorteggi grezzi. Stesso numero e tipo di interventi e stessi pesi rimossi entro gruppi compatibili. Le medie della prima sezione usano pesi a massima entropia calcolati a posteriori per uguagliare l’esposizione media effettiva del modello, senza imporre lo stesso calendario giornaliero. Solo 13 CAGR distinti in EU con protezione. UNICA scalata moltiplica i rendimenti giornalieri per il rapporto delle esposizioni medie, senza costi aggiuntivi. È una verifica di sensibilità.</p>
<p><b>Controlli.</b> Walk forward cumulativo dal 2022 senza scadenza, normalizzazione sul passato, solo esiti chiusi prima della decisione. Motore D2, costi di 15 punti base per lato più una unità per ordine, regole e altri layer invariati. Storico già esaminato. Le 768 estrazioni casuali non costituiscono nuove date indipendenti. Nessuna modifica operativa.</p></html>"""
Path('Perseo_ET154.html').write_text(out)
