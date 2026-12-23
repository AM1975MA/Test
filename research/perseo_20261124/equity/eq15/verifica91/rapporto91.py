from pathlib import Path
import pandas as pd,numpy as np
R=Path('eq15')
def data(n):return pd.read_csv(R/(n+'.csv'))
def fmt(v):return f'{v:.2f}'.replace('.',',')
def pct(v):return fmt(v*100)+'%'
def euro(v):return f'{v:,.0f}'.replace(',','.')+' €'
def table(cols,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in cols)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td'+(' class="neg"' if str(t).startswith('-') else '')+'>'+str(t)+'</td>' for t in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def details(title,body):return '<details><summary>'+title+'</summary>'+body+'</details>'
def h2(t):return '<h2>'+t+'</h2>'
def p(t):return '<p>'+t+'</p>'
cat=data('catalogo');stress=data('stress');month=data('mesi91')
tags='HKCA';lab=['H · Storico','K · Fisso','C · Ristima','A · Autonomo']
col=['#116655','#ae5a0e','#2464ae','#912e59']
def get(t,year,mod,co):
 d=cat.query('ramo==@t and origine==@year and modello==@mod and conto==@co')
 return d.sort_values('mesi').iloc[-1]
def annual(year=2024,mod='X',co='P',metric='rendimento'):
 d=cat.query('origine==@year and modello==@mod and conto==@co and mesi<=12').pivot(index='dal',columns='ramo',values=metric)
 return table(['Anno']+lab,[[r[:4]+('¹' if r[:4]=='2026' else '')]+[pct(row[t]) for t in tags] for r,row in d.iterrows()])
def metrics(year=2024,mod='X',co='P'):
 rows=[]
 for t,label in zip(tags,lab):
  z=get(t,year,mod,co);a=stress.query('ramo==@t and origine==@year and modello==@mod and conto==@co and scenario=="base"').iloc[0]
  rows.append([label,pct(z.cagr),euro(z.finale),pct(z.dd),pct(z.mediana_cagr),fmt(a.sharpe),fmt(a.sortino),int(z.ordini),euro(z.costi)])
 return table(['Serie','CAGR','Finale','Calo max','Mediana 90','Sharpe','Sortino','Ordini','Costi'],rows)
def chart(year):
 plot='<svg role="img" aria-label="Patrimonio mensile di X in euro, conto prudente" viewBox="0 0 760 278">'
 for v in range(0,60001,10000):
  y=244-v/260
  plot+=f'<path d="M56 {y}H745" stroke="#d7e3e3"/><text x="46" y="{y+4}" text-anchor="end">{v//1000}k</text>'
 for color,t in zip(col,tags):
  z=month.query('origine==@year and ramo==@t and conto=="P" and modello=="X"')
  y=np.r_[10000,z.dopo];assert y.max()<62500
  x=np.linspace(56,745,len(y))
  coords=' '.join(f'{a:.2f},{244-b/260:.2f}' for a,b in zip(x,y))
  plot+=f'<polyline points="{coords}" stroke="{color}" stroke-width="2.7" fill="none" stroke-linejoin="round"/>'
 for j in range(0,len(y),12):plot+=f'<text x="{x[j]}" y="266" text-anchor="middle">{year+j//12}</text>'
 return '<div class="legend">'+''.join(f'<b style="color:{c}">━ {l}</b>' for c,l in zip(col,lab))+'</div>'+plot+'</svg>'
out="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · EQ15 | Replica sui 90 panieri e catalogo TR</title>
<style>*{box-sizing:border-box}body{margin:0;color:#16303a;background:#edf3f3;font:16px/1.53 system-ui,sans-serif}main{max-width:1020px;margin:auto;background:white;padding:clamp(15px,4vw,47px)}header{background:#113744;color:white;padding:26px;border-radius:14px}small,footer{font-size:14px;color:#476271}header small{color:#8ce4cf;letter-spacing:1px}h1{font-size:clamp(25px,4vw,38px);line-height:1.15;max-width:800px}h2{font-size:23px;margin-top:35px;border-top:1px solid #c7d9de;padding-top:20px;line-height:1.25}h3{margin-bottom:5px}a{color:#086459}.scroll{overflow:auto;margin:12px 0}table{width:100%;border-spacing:0;font:14px/1.4 system-ui;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px;white-space:nowrap}th{background:#143e4c;color:white}td{border-bottom:1px solid #e0ebee}tr:nth-child(even){background:#f3f8f8}tr:hover{background:#e5f4ea}td:first-child,th:first-child{text-align:left;font-weight:650}summary{cursor:pointer;font-weight:650;color:#0b5b59}details{border:1px solid #c9dbdf;border-radius:8px;padding:12px;margin:10px 0}svg{width:100%;font:13px system-ui;fill:#445e6f}.legend{display:flex;flex-wrap:wrap;gap:14px;font-size:14px;margin-top:14px}.call{background:#fdf4e6;padding:14px;border-left:4px solid #b96914}.neg{color:#a12739}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:15px;margin-top:16px}.grid div{background:#edf5f5;padding:14px;border-radius:8px}footer{margin:24px 0}@media print{body{background:white}main{padding:0}table{font-size:11px}details,svg,table{break-inside:avoid}.scroll{overflow:visible}th{background:#eee;color:#173042}}</style>
<main><header><small>PERSEO ETF  /  EQ15  /  23 DIC 2026</small><h1>Quanto resta del rendimento di X quando si congela il modello?</h1>Trade Republic · Conti simulati con 10.000 € · Catalogo e 90 panieri sovrapposti</header>
<p><strong>La replica storica torna al 57,63% annuo dal 2024.</strong> Tenendo fermi i tre moduli di gennaio 2024 si ottiene il 53,98%. Il risultato scende al 14,30% quando il sistema deve anche ricostruire autonomamente la selezione degli ETF. Le ipotesi e le date cambiano insieme. Il divario complessivo non misura da solo il valore del riaddestramento.</p>
<div class="grid"><div><b>H · Storico</b><br>Piani, pesi e allarmi archiviati alle rispettive date. Le stime cambiano nel tempo. Replica EQ10 dal 2024 ed estensione EQ11 dal 2020.</div><div><b>K · Fisso</b><br>Coefficienti e trasformazioni di gennaio 2024 bloccati per DIN, O_7 e freno. Coppie e calendario originali. I segnali possono cambiare con i dati.</div><div><b>C · Ristima condizionata</b><br>EQ12 con stime progressive dal 2019. Conserva mandati, graduatorie e calendario storici a monte. Alcune coppie cambiano.</div><div><b>A · Autonomo</b><br>EQ12 con selezione mensile ricostruita. Usa 13 piani momentum a 63 sedute, 66 U19 e 3 M5. Ristime su pannelli datati.</div></div>"""
out+=h2('01   ·   Il confronto a parità di partenza')+p('X sul catalogo TR prudente P, dal 2 gennaio 2024 al 2 novembre 2026. Si azzera il conto e si conservano le informazioni già maturate. I rendimenti annui seguono gli intervalli fra le prime aperture mensili.')+annual()+'<small>¹ Il 2026 comprende dieci mesi. La tabella riporta il rendimento composto del periodo, senza annualizzare.</small>'+chart(2024)+metrics()
out+=p('<b>2024.</b> La serie autonoma perde il 2,58% mentre le altre guadagnano oltre il 23%. <b>2025.</b> I parametri fissi e la replica storica differiscono di soli 0,16 punti. La ristima condizionata resta indietro di 13,61 punti rispetto alla replica. <b>2026.</b> La replica storica supera il fisso di 11,26 punti nei primi dieci mesi. A febbraio X storica guadagna il 23,47%, contro il 6,37% di A.')
for mod in ['UO','UNICA']:out+=details(mod+' · Ripartenza 2024',annual(2024,mod)+metrics(2024,mod))
out+=h2('02   ·   Lo stesso conto per 82 mesi')+'<div class="call"><b>Dal 2020 al 2023 K usa informazioni future.</b> È un esperimento retrospettivo. H nel 2020–21 usa il percorso comune. Nel 2022–23 X attiva le proprie difese con DIN neutrale, UO segue UNICA. I parametri originali di DIN e O_7 entrano dal 2024.</div>'+annual(2020)+chart(2020)+metrics(2020)
out+=p('A perde terreno nel 2021 e nel 2022. Nel 2023 recupera il 23,89% e supera le altre tre versioni. Al 2 gennaio 2024 i 10.000 € iniziali sono diventati circa 8.983 € in A e 12.021 € in H. Con quote intere e limiti di volume questo cambia anche le quantità acquistabili negli anni successivi.')
for mod in ['UO','UNICA']:out+=details(mod+' · Conto continuo',annual(2020,mod)+metrics(2020,mod))
out+=h2('03   ·   Dove nasce lo scarto')+p('Fra H e C le coppie di X divergono in due intervalli. Dal 3 settembre al 1° ottobre 2025, H detiene G2X.DE e C W1TB.DE accanto a IS0E.DE. Dal 2 luglio al 3 agosto 2026, H sceglie CIB0.DE e C VVSM.DE accanto a WMIN.DE. Le date si riferiscono ai piani. Il conto può restare parzialmente liquido.')
br=data('ponte').query('origine==2024').set_index('passo')
out+=table(['Modifica di C dal 2024','CAGR X','Finale'],[[label,pct(br.loc[t].cagr),euro(br.loc[t].finale)] for t,label in [('C','C invariata'),('settembre','Piano storico di settembre'),('luglio','Piano storico di luglio'),('entrambi','Entrambi i piani'),('solo_nomi','Solo ETF sostituiti nei due periodi'),('H','H completa')]])
out+=p('Ripristinando i due piani si recuperano 8,35 dei 10,62 punti fra C e H. Le sostituzioni sono state scelte dopo aver visto i risultati. Il confronto non dimostra che si sarebbero potuti individuare i titoli migliori in anticipo.')
out+=p('Fra C e A cambia invece gran parte della selezione. A date comuni e pesi 50/50, sui 82 mesi le coppie di X storiche producono il 14,75% annuo contro l’1,88% delle autonome. Prevalgono in 81 panieri su 90. Con tutte le regole di X, C mensile arriva al 18,96% e con 23 revisioni al 22,05%.')
out+=h2('04   ·   Che cosa cambia bloccando le tre protezioni')+p('Nei 34 mesi dal 2024, K cede 3,65 punti annui rispetto a H. Le otto combinazioni mostrano che il peso assegnato ai due ETF da DIN spiega quasi tutta la differenza. L’attribuzione media i contributi nei sei possibili ordini di sostituzione, a coppie identiche.')
out+=table(['Modulo bloccato','Contributo al CAGR','Mediana contributo','Panieri positivi'],[[r.blocco,fmt(100*r.contributo)+' pp',fmt(100*r.mediana)+' pp',str(r.positivi)+'/90'] for r in data('attribuzione').query('origine==2024').itertuples()])
out+=p('K supera H in 6 panieri su 90 dal 2024. Sul catalogo, l’intervallo descrittivo al 95% della differenza K meno H va da −12,94 a +0,31 punti annui. Su questi dati il vantaggio degli aggiornamenti resta incerto. Confrontando H con C, azzerare per entrambe i tre mesi più favorevoli a H riduce il margine da 10,62 a 0,99 punti annui.')
out+=p('<strong>Controllo rispetto a UNICA.</strong> Dal 2024 X storica finisce con il 15,74% di capitale in più. Azzerando febbraio 2026 per entrambe, il vantaggio si inverte e X chiude il 6,99% sotto UNICA. Questa misura di concentrazione mantiene gli altri rendimenti mensili invariati.')
out+=h2('05   ·   Costi, rischio e trasferibilità')+p('CAGR di X su P con ripartenza nel 2024. Lo scenario congiunto raddoppia gli attriti variabili standard e lo scivolamento degli stop e ritarda di una seduta.')
s=stress.query('origine==2024 and conto=="P" and modello=="X"').pivot(index='scenario',columns='ramo',values='cagr')
out+=table(['Scenario']+lab,[[n]+[pct(s.loc[k,t]) for t in tags] for k,n in [('base','Base'),('costo','Costo doppio'),('ritardo','Una seduta dopo'),('congiunto','Congiunto')]])
for co in ['P','L']:
 for y in (2024,2020):
  out+=details(f'Mediane annue dei 90 panieri · {co} dal {y}',''.join('<h3>'+m+'</h3>'+annual(y,m,co,'mediana') for m in ['X','UO','UNICA']))
  if co=='L':out+=details(f'Conto L · Catalogo dal {y}',''.join('<h3>'+m+'</h3>'+annual(y,m,co)+metrics(y,m,co) for m in ['X','UO','UNICA']))
reg=data('frazionari')
for area in ['USA','EU','TR']:
 a=reg.query('area==@area').pivot(index='anno',columns=['modello','ramo'],values='rendimento')
 out+=details(area+' · Controllo a quote frazionarie EQ13T',p('Prezzi rettificati e quote frazionarie senza limiti di volume. Solo i due rami di EQ12. Conto in USD per USA e in EUR per EU e TR.')+table(['Anno']+[m+' '+t for m,t in a.columns],[[y]+[pct(i) for i in row] for y,row in a.iterrows()]))
out+=h2('06   ·   Verifiche e limiti')+p('Il confronto di 336 righe con la prima esecuzione di EQ15 conferma tutti gli ordini aggregati e i capitali entro un milionesimo di euro. I file originali contengono uscite datate di DIN e O_7. Per K ho ricostruito la stima di gennaio con esiti disponibili entro il 29 dicembre 2023 per DIN ed entro il 27 dicembre per O_7. Le previsioni e i pesi di DIN del primo trimestre coincidono entro la tolleranza, così come le tre letture di gennaio di O_7. Per il freno ho recuperato direttamente i parametri ET12. La graduatoria iniziale e le date restano storiche. La prova non congela un selettore completo a monte.')
out+=p('21.840 simulazioni principali e di controllo su P e L, incluse due partenze e la sensibilità sul calendario del trailing. In 8.736 repliche con archivio di riferimento, 3.784.489 eseguiti verificati per giorno, ETF, quantità, prezzo, costo e stop. Scarto massimo sui saldi mensili pari a zero. La ricostruzione dagli eseguiti differisce per meno di 0,000001 €. Bootstrap circolare di 10.000 campioni con blocchi sincronizzati di sei mesi. Intervalli puntuali, panieri sovrapposti e storico già studiato.')
out+=p('P consente acquisti fino all’1% del volume mediano delle 20 sedute precedenti, L al 5%. Quote intere, un euro per ordine, 15 punti base per lato, altri 10 sugli stop e in P 50 aggiuntivi sulle vendite oltre il 5%. Distribuzioni lorde separate. Imposte e liquidazione finale escluse. Calo massimo alle aperture. Sharpe e Sortino annualizzati dai mesi con soglia zero. Quotazioni Xetra come approssimazione. Sul conto H di X dal 2020 cinque eseguiti superano il volume riportato, quattro a volume nullo. La disponibilità degli strumenti su TR alle date storiche resta da provare.')
out+='<footer>Perseo · Ricerca storica · Nessuna promozione operativa. UNICA resta il riferimento. Verificare su nuove date la selezione USA e il passaggio agli equivalenti TR. <a href="https://github.com/AM1975MA/Test/blob/26fac4bf9c99ddad85e028850c524d3301d940f6/research/perseo_20261124/equity/eq15/PIANO.md">Piano EQ15</a></footer></main></html>'
Path('Perseo_EQ15_annuale.html').write_text(out.replace('sui 82','sugli 82'))
