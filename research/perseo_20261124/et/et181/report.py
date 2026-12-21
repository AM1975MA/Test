from pathlib import Path
import pandas as pd
import html
H=Path(__file__).parent.resolve()
read=lambda f:pd.read_csv(H/f,float_precision='round_trip')
M=['USA','EU','TR'];R=['U0000','E0000','E0013','E0414'];N=dict(U0000='UNICA',E0000='E14',E0013='E0013',E0414='E0414')
A=read('conti.csv').set_index(['ref','policy','period','scenario','market'])
F=read('previsioni.csv').merge(read('esiti.csv'))
B=read('confronti.csv')
def fmt(x,sign=False):
    if abs(x)<1.e-10:x=0
    return (('+' if sign and x>0 else '')+f'{100*x:.2f}').replace('.',',').replace('-','−')
def pct(x):return fmt(x)+'%'
def tbl(headers,rows):
    return '<div class="table"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in headers)+'</tr></thead><tbody>'+''.join('<tr class="'+c+'">'+''.join('<td>'+str(v)+'</td>' for v in r)+'</tr>' for c,r in rows)+'</tbody></table></div>'
def both(period,sc,col):
    return tbl(['Regola']+M,[('up' if p=='C' else '',[N[r]+(' + C' if p=='C' else '')]+[pct(A.loc[(r,p,period,sc,m),col]) for m in M]) for r in R for p in ['REF','C']])
def impact():
    rows=[]
    for p,label in [('P','P · Probabilità'),('V','V · Valore netto'),('C','C · Entrambi'),('M','M · Trend'),('H','H · Parità')]:
        h=B[(B.ref=='E0000')&(B.control=='E0000')&(B.policy==p)].set_index('market')
        rows.append(('up' if p=='C' else '',[label]+[fmt(h.loc[m,'delta'],True) for m in M]))
    return tbl(['Δ punti']+M,rows)
def event():
    out=''
    for x in F[F.C].itertuples():
        out+=f'<article><small>{x.market} &nbsp; · &nbsp; {pd.Timestamp(x.date):%d/%m/%Y}</small><h3>{x.fav} → {x.other}</h3><div>Probabilità stimata di vittoria <b>{pct(x.p)}</b></div><div>Vantaggio di prezzo osservato <b>{fmt(x.spread,True)}</b></div><div>Vantaggio netto isolato <b>{fmt(x.gain,True)}</b></div></article>'
    return out
def tabs(controls):
    return '<div class="tabs">'+''.join(f'<input type="radio" name="sc" id="r{i}" '+('checked' if i==0 else '')+f'><label for="r{i}">{name}</label><div class="content">'+both(per,sc,col)+'<p class="muted">'+desc+'</p></div>' for i,(name,per,sc,col,desc) in enumerate(controls))+'</div>'
controls=[('34 mesi','test','base','cagr','CAGR su gennaio 2024–ottobre 2026. Crescita composta annualizzata su giorni effettivi.'),
('58 mesi','tot','base','cagr','CAGR da gennaio 2022. Nei primi 24 mesi i pesi restano identici alla corrispondente strategia di partenza.'),
('Calo massimo','test','base','mdd','Perdita massima dal picco alle aperture nei 34 mesi di sviluppo.'),
('30 pb','test','cost','cagr','CAGR con costo proporzionale doppio e ticket invariato.'),
('Ritardo','test','lag','cagr','CAGR con esecuzione ritardata di una seduta, costi base.'),
('Congiunto','test','joint','cagr','CAGR con 30 pb per lato, una seduta di ritardo e altri 10 pb sugli stop.')]
s="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ET181 · Quando invertire i pesi?</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f5f2;color:#132f3d;font:16px/1.53 system-ui,sans-serif;font-variant-numeric:tabular-nums}header{background:#112e3c;color:white;border-bottom:5px solid #68cfaa}header div,main{max-width:950px;margin:auto;padding:28px 24px}header div{padding:34px 26px}header p{max-width:74ch;color:#e8f4f5;margin-bottom:0}header small{color:#8fddc3}h1{font:500 clamp(32px,5.6vw,51px)/1.07 Georgia,serif;letter-spacing:-.03em;margin:19px 0}main{padding-top:8px}section{margin:19px 0;background:white;padding:25px;border:1px solid #d6e0dd;border-radius:12px}small{font-size:12px;color:#0c6854;letter-spacing:.08em;font-weight:720}h2{font-size:clamp(21px,3vw,27px);line-height:1.21;letter-spacing:-.02em;margin:6px 0 16px}h3{font-size:17px;margin:6px 0}p{margin:10px 0 15px}p:last-child{margin-bottom:0}b{font-weight:680}.muted,footer{font-size:14px;color:#49606e}.table{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:15px}th,td{text-align:right;padding:8px 11px;border-bottom:1px solid #e4e9e9;white-space:nowrap}th{font-size:13px;color:#536879}td:first-child,th:first-child{text-align:left}.up{color:#005d4b;background:#e6f5ee;font-weight:660}.call{background:#fff3dc;border-left:4px solid #bd7928;padding:12px 15px;margin-top:12px}
.tabs{display:flex;flex-wrap:wrap;gap:6px}.tabs>input{position:absolute;opacity:0;width:1px}.tabs>label{padding:7px 12px;font-size:14px;color:#174652;background:#eef3f2;cursor:pointer;border-radius:8px}.tabs>input:checked+label{background:#125d53;color:#fff}.tabs>input:focus-visible+label{outline:2px solid #c37d28}.tabs>.content{display:none;order:5;width:100%;margin-top:7px}.tabs>input:checked+label+.content{display:block}
article{border-top:1px solid #d8e2de;padding:12px 0}article div{display:flex;justify-content:space-between;font-size:14px;gap:8px}article h3{overflow-wrap:anywhere}summary{cursor:pointer;font-weight:620;padding:6px 0}a{color:#006950}footer{margin:20px 2px 32px}.meter{display:grid;grid-template-columns:45px 1fr 77px;align-items:center;margin:10px 0;gap:10px}.track{background:#e5efeb;border-radius:3px;height:15px}.ink{background:#147965;border-radius:3px;height:100%}.meter b{text-align:right;font-size:14px}
@media(max-width:600px){main{padding:2px 9px}header div{padding:22px 18px}section{padding:16px 13px}body{font-size:15px}td,th{font-size:13px;padding:8px 5px}td:first-child{white-space:normal}.tabs>label{font-size:13px;padding:7px 10px}.meter{gap:4px}.table{margin:0 -4px}}
@media print{body{background:white}header{background:white;color:#112e3c}header p,header small{color:inherit}section{break-inside:avoid}label{display:none}.table{overflow:visible}}
</style></head><body>
<header><div><small>PERSEO &nbsp; / &nbsp; ET181 A–G &nbsp; · &nbsp; 21 DICEMBRE 2026</small><h1>Quando conviene invertire<br>i pesi dei due ETF?</h1><p>Il doppio segnale cambia 5 scelte su 111. Il risultato migliore arriva dagli Stati Uniti, dove entrambe le inversioni riguardano VTI e UNG. Il campione è troppo ristretto per cambiare la strategia.</p></div></header>
<main><section><small>01 &nbsp; / &nbsp; RISULTATO</small><h2>Un solo vincitore in più su 111 decisioni</h2>
<p>Dal primo piano del 2024 al termine di ottobre 2026, il favorito di partenza vince 65 confronti di prezzo su 111. Richiedendo che il compagno superi il favorito sia nella probabilità di vittoria sia nel vantaggio netto stimato, le scelte corrette salgono a 66.</p>"""
s+=tbl(['Decisioni corrette']+M,[('',['Favorito','22 / 34','22 / 34','21 / 43']),('up',['Doppio segnale C','22 / 34','23 / 34','21 / 43']),('',['Inversioni','2','1','2'])])
s+="""<p class="muted">TR comprende nove revisioni in più nei 34 mesi. Se si assegna lo stesso peso ai mesi, la quota corretta in TR scende dal 50% al 48,53%. La frequenza di successo e il risultato economico possono divergere. Uno stop può intervenire prima del rinnovo. I conti si sovrappongono e le decisioni non sono 111 prove indipendenti.</p>
<div class="call"><b>Verdetto</b> · Conservare UNICA ed E14 come candidata. Nessuna delle 20 combinazioni supera i criteri per passare alla verifica prospettica. E0013 ed E0414 restano simulazioni storiche.</div></section>
<section><small>02 &nbsp; / &nbsp; CONTO</small><h2>Cosa aggiunge il doppio segnale C?</h2><p>La riga evidenziata scambia i pesi solo se entrambe le previsioni favoriscono il secondo ETF. La riga immediatamente precedente usa lo stesso sistema di pesi e difese senza inversione.</p>"""
s+=tabs(controls)
s+="""<p><b>Confronto con ET180.</b> Passando alla scheda dei 58 mesi si ritrovano i CAGR originari. Le nuove regole producono azioni solo dal 2024. I valori sui 34 mesi sono più elevati soprattutto per la diversa finestra temporale.</p></section>
<section><small>03 &nbsp; / &nbsp; STRADE PROVATE</small><h2>Separare il prezzo dal risultato netto</h2><p>P prevede se il secondo ETF supererà il primo. V stima il beneficio dello scambio dei pesi dopo gli attriti e le difese di E14. C richiede entrambe le condizioni. M verifica la prevalenza recente a 21 e 63 sedute. H riduce il peso del favorito al 50% nei casi di concordanza.</p>"""
s+=impact()
s+="""<p class="muted">Differenze di CAGR su E14 in punti percentuali, 34 mesi di sviluppo. P inverte sette piani, V quaranta, C e H cinque, M uno. M non produce segnali negli USA e in TR.</p><p><b>Europa.</b> Con V soltanto 4 delle 11 inversioni scelgono il vincitore. Il CAGR scende di 5,00 punti. Con C rimane un solo intervento. Il beneficio di 0,12 punti diventa una perdita di 0,17 con una seduta di ritardo.</p>
<p><b>Trade Republic.</b> V migliora la frequenza di scelta da 21 a 25 vincitori su 43 ma perde 1,75 punti di CAGR. Il valore degli errori conta più della sola frequenza.</p></section>
<section><small>04 &nbsp; / &nbsp; LE CINQUE DECISIONI</small><h2>Quali scambi hanno inciso?</h2><p>La freccia indica a chi passa il peso maggiore. Le ultime due righe di ogni scheda sono punti logaritmici nel singolo intervallo. La prima confronta i prezzi dei due fondi, la seconda confronta il conto con la singola inversione rispetto a E14. Non si sommano per ottenere il CAGR.</p>"""
s+=event()
s+="""<p class="call"><b>Quanto pesa maggio 2024?</b> Il 2 maggio E14 con C mantiene l’allocazione di aprile senza nuovi ordini. Ripristinando il solo piano USA di maggio, il vantaggio su E14 scende da 7,75 a 0,64 punti annui. Ripristinando anche aprile si azzera. Togliere quella coppia dai dati di stima lascia invariate le scelte.</p></section>
<section><small>05 &nbsp; / &nbsp; VERIFICA A POSTERIORI</small><h2>Quanto margine rimane all’interno della coppia?</h2>
<p>In questa sola diagnosi si conosce in anticipo il vincitore di prezzo, impossibile nelle decisioni reali. Il grafico mostra l'incremento di CAGR rispetto a E14, in punti percentuali.</p>"""
for x in read('futuro.csv').query("code=='FUTURO_PREZZO'").itertuples():
    s+=f'<div class="meter"><span>{x.market}</span><div class="track"><div class="ink" style="width:{x.delta/.30*100:.3f}%"></div></div><b>{fmt(x.delta,True)} pp</b></div>'
s+="""<p>L'Europa offre il minor margine storico per questa specifica scelta. Qui il confronto successivo più utile riguarda quali strumenti entrano nella coppia. Il risultato con informazione futura non misura un rendimento ottenibile e neppure un massimo matematico.</p></section>
<section><small>06 &nbsp; / &nbsp; CONTROLLI</small><h2>Perché il risultato resta esplorativo</h2><details open><summary>Dati, tempi e costi</summary><p>Conti separati in dollari per USA e in euro per EU e TR. Stato dal 2020. Dati di stima dal 2022, decisioni su 34 mesi dal 2024, ultima apertura 2 novembre 2026. Stima trimestrale sui soli risultati maturi con embargo di una seduta. Costo 15 punti base per lato più 1 per ordine, prima delle imposte. Disponibilità originaria, eseguibilità e rendimenti totali da verificare.</p></details>
<details><summary>Concentrazione, stress e incertezza</summary><p>Su TR l'esclusione dell'intervento favorevole in agosto 2026 porta il vantaggio a −0,17 punti. Con un trimestre in più di embargo il risultato rispetto a E14 passa a +6,18 / +0,12 / −1,75 punti. In USA l'incremento di C su E14 è positivo anche con costi e ritardo maggiori, ma dipende dalla stessa coppia.</p><p>12.000 ricampionamenti sincronizzati su blocchi di sei mesi, con controlli a tre e dodici. Nessun vantaggio simultaneo al 95% rispetto alla corrispondente strategia senza il nuovo segnale. Le quattro differenze positive riguardano soltanto E0414 modificata rispetto a UNICA negli Stati Uniti e non isolano la nuova previsione. I 34 mesi sono già stati usati per sviluppare ET180.</p></details></section>
<footer>Perseo ETF · Ricerca storica. <a href="https://github.com/AM1975MA/Test/tree/29c980baca446ba0d7bac85ffa1ea42a4b8715db/research/perseo_20261124/et/et181">Protocolli e tabelle verificabili</a>. Simulazioni su serie storiche. Nessun ordine reale.</footer></main></body></html>"""
(H.parent/'Perseo_ET181.html').write_text(s)
