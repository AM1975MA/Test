from pathlib import Path
from html import escape
import re,pandas as pd
def read(n):return pd.read_csv("p1/"+n+".csv")
def fmt(x,sign=False):
    if pd.isna(x):return '—'
    return (f"{x:+.2f}" if sign else f"{x:.2f}").replace('.',',').replace('-','−')
def n(x):return f'{int(x):,}'.replace(',','.')
def table(cols,rows,kind=''):
    def cells(a,tag):return ''.join(f'<{tag}>{v}</{tag}>' for v in a)
    return '<div class="scroll"><table class="'+kind+'"><thead><tr>'+cells(cols,'th')+'</tr></thead><tbody>'+''.join('<tr>'+cells(row,'td')+'</tr>' for row in rows)+'</tbody></table></div>'
def md(s):
    s=escape(s)
    s=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<a href="\2">\1</a>',s)
    s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'\1',s)
    return re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
def paragraphs(s):
    return ''.join('<p>'+md(l)+'</p>' for l in s.strip().split('\n') if l.strip())
lit=Path('p1/RICERCA.md').read_text()
h="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · L04P1 · I movimenti collettivi</title>
<style>
*{box-sizing:border-box}body{background:#f8f6f0;color:#153746;margin:0;font:17px/1.53 system-ui,sans-serif}
main,header div,footer,nav div{max-width:980px;margin:auto;padding:26px 26px}header{background:#103344;color:white}header div{padding-block:42px}
h1,h2,h3{font-family:Georgia,serif;font-weight:400;line-height:1.13}h1{font-size:clamp(39px,5vw,58px);max-width:780px;margin:17px 0}
h2{font-size:32px;margin:38px 0 16px}h3{font-size:25px}header p{max-width:705px;margin-bottom:0;color:#e3efea}small{font-size:13px;font-weight:bold;letter-spacing:.09em}header small{color:#a6e2ca}
nav{background:#fff;border-bottom:1px solid #d6e0df}nav div{display:flex;flex-wrap:wrap;gap:12px 26px;padding-block:14px}a{color:#00695d;text-underline-offset:3px}
nav a{font-size:15px;font-weight:600;text-decoration:none}
section{margin-bottom:28px}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:15px;background:white;font-variant-numeric:tabular-nums}
th,td{text-align:right;border-bottom:1px solid #dfe6e2;padding:10px 12px}th{background:#dcece6}th:first-child,td:first-child{text-align:left}tbody tr:hover{background:#faf1de}
.refs{white-space:normal}.refs td,.refs th{text-align:left;vertical-align:top}.refs td:nth-child(2){width:38%}.refs td:nth-child(3){min-width:215px}
details{margin:10px 0;border-bottom:1px solid #cad7d6;padding:10px 0}summary{cursor:pointer;font-weight:650;color:#10554e;padding:5px 0}
.call{padding:16px 18px;border-left:4px solid #b85c35;background:#fff}.note,footer{font-size:15px;color:#415f69}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.cards div{background:#fff;padding:17px}.cards b{display:block;font:39px Georgia,serif;margin:3px 0 7px}.cards span{font-size:14px}
.legend{display:flex;gap:20px;flex-wrap:wrap}.legend b{font-size:14px;color:#006e63}.legend b:last-child{color:#a24724}
.line{display:grid;grid-template-columns:90px auto 70px;gap:12px;align-items:center;font-size:15px;margin-top:6px}.line div{background:#e8e6dd}.line i{display:block;background:#147769;height:13px}.line.alt i{background:#b55631}
.line strong{font-variant-numeric:tabular-nums;text-align:right}hr{border:none;border-top:1px solid #d3dddb;margin:18px 0}
@media(max-width:620px){main,header div,nav div,footer{padding-inline:15px}th,td{font-size:14px;padding:8px}.cards{grid-template-columns:1fr}.cards b{display:inline;font-size:27px;margin-right:10px}.cards div{padding:12px}.line{grid-template-columns:70px auto 58px;gap:8px}.refs,.refs tbody,.refs tr,.refs td{display:block}.refs thead{display:none}.refs td:nth-child(2){width:100%}.refs td:first-child{background:#dcece6}}
@media print{details>*{display:block!important}nav{display:none}body{font-size:11pt}tr,.cards{break-inside:avoid}td,th{font-size:10pt;padding:5px}a{color:inherit}}
</style></head>
<body><header><div><small>PERSEO ETF　/　L04P1　·　23 DIC 2026</small><h1>La PCA intercetta alcune inversioni, ma rende il segno meno stabile su TR</h1>
<p>Il settore da solo resta il riferimento. Aggiungere i movimenti collettivi riduce l’accuratezza bilanciata dal 59,89% al 59,16% sul decile A2 di Trade Republic.</p></div></header>
<nav><div><a href="#tr">Diagnosi TR</a><a href="#aree">Tre mercati</a><a href="#metodo">Walk-forward</a><a href="#studi">Ricerca SciSpace</a></div></nav>
<main><small>55.088 PREVISIONI PER METODO　·　34 RINNOVI PER AREA</small>
<section id="tr"><h2>Dove cambia il risultato</h2>
<p>Il decile A2 raccoglie gli ETF per cui Perseo anticipa i movimenti più ampi. Valutiamo il verso dei 2.659 movimenti TR di almeno il 3% in venti sedute. In 303 casi il nuovo segnale ha ribaltato la previsione del settore.</p>
<div class="cards"><div><b>145</b><span>errori corretti</span></div><div><b>158</b><span>errori introdotti</span></div><div><b>−13</b><span>segni corretti nel saldo</span></div></div>
<p class="note">Il saldo semplice è +21 sui rialzi e −34 sui ribassi. L’accuratezza bilanciata (BA) dà lo stesso peso ai due versi e tiene conto di date, famiglie e linee.</p>
<h3>Quale verso individua meglio?</h3>
<div class="legend"><b>■ Settore S</b><b>■ Settore con PCA, SG</b></div>"""
s=read('summary');a=read('annual');b=read('baskets');z=read('bands')
def summary(m,g='A2_dec'):return s[(s.m==m)&(s.g==g)].set_index('method')
tr=summary('TR')
for text,key in [('Rialzi','tpr'),('Ribassi','tnr'),('BA','BA')]:
    for k in ['S','SG']:
        v=tr.loc[k,key]
        h+=f'<div class="line {"" if k=="S" else "alt"}"><span>{text if k=="S" else ""}</span><div><i style="width:{v}%"></i></div><strong>{fmt(v)}%</strong></div>'
    h+='<hr>'
h+='<h3>Stabilità sulle coppie di estremi consecutivi</h3>'
h+=table(['Metodo','BA %','Danni / 852','Recuperi','Inversioni esatte / 584'],[[l,fmt(tr.loc[k,'BA']),n(tr.loc[k,'harm']),n(tr.loc[k,'fix']),n(tr.loc[k,'exact'])] for l,k in [('Settore S','S'),('Gruppo G','G'),('Combinazione SG','SG')]])
h+="""<p>A verso invariato, un cambio è dannoso se trasforma un segno corretto in un errore, utile se lo corregge. Le inversioni esatte richiedono entrambi i segni giusti.</p>
<p class="call">Con SG i cambi a verso invariato scendono da 325 a 323. Il dettaglio mostra 23 danni in più e 25 recuperi in meno. G da solo centra 30 inversioni in più del settore, ma causa 132 danni aggiuntivi.</p></section>
<section id="aree"><h2>Una regola, tre mercati</h2><p>Il confronto principale aggiunge a due parti di settore una parte del segnale di gruppo. Le bande usano blocchi di sei mesi. Le differenze sono in punti percentuali.</p>"""
rows=[]
for m in ['TR','USA','EU']:
    r=summary(m);d=z[(z.m==m)&(z.L==6)&(z.metric=='BA')].iloc[0];j=b[(b.m==m)&(b.g=='A2_dec')&(b.method=='SG')].iloc[0]
    rows.append([m,fmt(r.loc['S','BA']),fmt(r.loc['SG','BA']),fmt(d.estimate,True),fmt(d.lo)+' a '+fmt(d.hi),n(j.meet)+'/90'])
h+=table(['A2','S %','SG %','Δ BA','Banda 95%¹','Panieri idonei'],rows)
h+='<p class="note">¹ Bande simultanee per tre misure entro ciascun mercato e lunghezza di blocco. I panieri idonei rispettano i tre margini puntuali. Sono sovrapposti. Il guadagno USA si basa su 197 estremi e il tasso di danni cresce di 6,94 punti.</p>'
names=['Settore S','Residuo R','Dieci vicini P','Individuale I','Primo fattore M','Fattori 2–6 G','Fattori 1–6 F','Settore + I','Settore + M','Settore + G','Settore + F','Settore + G permutato']
for m in ['TR','USA','EU']:
    r=summary(m);t=r.loc['SG'];j=b[(b.m==m)&(b.g=='A2_dec')&(b.method=='SG')].iloc[0]
    h+=f'<details><summary>{m} · 12 metodi, anni e perimetri</summary><p>{n(t.n)} righe A2, {n(t.valid)} esiti disponibili, {n(t.ext)} estremi. {n(t.stable)} coppie a verso stabile, {n(t.reversed)} inversioni. BA migliore di S in {n(j.betterBA)} dei 90 panieri. Scarto mediano {fmt(j.dBA,True)} punti.</p>'
    h+=table(['A2','BA %','Rialzi %','Ribassi %','Danni','Esatte'],[[l,fmt(v.BA),fmt(v.tpr),fmt(v.tnr),n(v.harm),n(v.exact)] for l,v in zip(names,r.itertuples())])
    h+='<h3>BA per anno e perimetro</h3>'
    rr=[]
    for yr in [2024,2025,2026]:
        v=a[(a.m==m)&(a.g=='A2_dec')&(a.year==yr)].set_index('method')
        rr.append(['A2 '+str(yr)]+[fmt(v.loc[k,'BA']) for k in ['S','G','SG']])
    for g,l in zip(['cat','common','O_dec','O_10','F7'],['Catalogo','Comune ORIG','Decile ORIG','Primi dieci ORIG','Titolari F7']):
        v=summary(m,g);rr.append([l]+[fmt(v.loc[k,'BA']) for k in ['S','G','SG']])
    h+=table(['Perimetro','S %','G %','SG %'],rr)
    h+='<p class="note">Il 2026 include i rinnovi fino a ottobre. Solo '+n(summary(m,'F7').loc['S','ext_pairs'])+' coppie estreme su F7.</p></details>'
h+="""
<details><summary>Quanto aggiungono gli altri ticker?</summary><p>Confronto esplorativo su TR A2. A parità di metodo di somiglianza, G supera il segnale individuale I di 5,83 punti di BA. La banda a sei mesi va da −3,47 a +13,66. Contro i dieci vicini P perde 0,49 punti.</p>
<p>Nella combinazione col settore, i gruppi aggiungono 0,08 punti rispetto ai soli dati individuali e 1,06 rispetto al segnale di gruppo permutato. Le bande includono zero. Le differenze non provano un vantaggio stabile.</p></details></section>
<section id="metodo"><h2>Come abbiamo protetto la cronologia</h2>
<ol><li><b>Stima.</b> A ogni rinnovo stimiamo la PCA sui 120 rendimenti di ciascun ETF precedenti il blocco di osservazione.</li>
<li><b>Osservazione.</b> Proiettiamo le ultime 60 sedute concluse con la base già stimata, escludendo il contributo diretto del singolo ETF. Il primo fattore descrive il movimento dominante. I cinque successivi individuano gruppi che si muovono insieme.</li>
<li><b>Confronto.</b> Per 5, 10, 20, 40 e 60 sedute confrontiamo la posizione relativa del titolo con casi passati di rialzo e ribasso estremo. Usiamo soltanto episodi la cui ventesima seduta è già chiusa.</li>
<li><b>Verifica.</b> I dati di addestramento partono da aprile 2022. I risultati coprono gennaio 2024–ottobre 2026. Nessuno dei tre mercati supera contemporaneamente tutti i criteri.</li></ol>
<details><summary>Soglie, copertura e controllo indipendente</summary>
<p>Richiesti almeno +3 punti di BA con limite inferiore sopra zero, danni entro +2 e inversioni esatte sopra −5. Controlli con 10.000 campioni appaiati per blocchi da 3 e 6 mesi e omissione di ogni anno. Le bande non correggono per tutti gli esperimenti svolti sul progetto.</p>
<p>Su TR A2 mancano 700 esiti su 4.661. Sono necessari scambi in tutte le venti sedute. Sugli estremi con serie più complete (2.418) S ottiene 59,45% e SG 58,91%. Il controllo indipendente con decomposizione ai valori singolari replica gli esiti A2. Un solo segno SG su TR varia per un pareggio numerico, fuori da A2 e dagli estremi.</p>
<p>Serie ricostruite e storico già studiato. La struttura temporale del test non dimostra causalità economica. Nessun aggiornamento di portafoglio.</p></details></section>
<section id="studi"><h2>Ricerca SciSpace · 14 contributi</h2>"""
h+=paragraphs(lit.split('## Quattro')[0].split('\n',1)[1])
for part in lit.split('\n## ')[1:-1]:
    title,body=part.split('\n',1);h+='<details><summary>'+title+'</summary>'+paragraphs(body)+'</details>'
data=[[md(v.strip()) for v in l.strip('|').split('|')] for l in lit.splitlines() if l.startswith('| ')][1:]
assert len(data)==14
h+='<details><summary>Apri la matrice con i 14 riferimenti SciSpace</summary>'+table(['N.','Autore e studio','Risultato e limite'],data,'refs')+'</details></section>'
h+='<p class="call"><b>Decisione</b> · Conservare il settore su A2. Il prossimo confronto utile riguarda l’ordine in cui i gruppi si muovono. Servono periodi nuovi e composizioni storiche verificabili.</p></main>'
h+='<footer>'+md(Path('p1/README.md').read_text().splitlines()[4].split(' · [Replica]')[0])+'</footer></body></html>'
Path('Perseo_L04P1.html').write_text(h)
