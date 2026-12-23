from pathlib import Path
from html import escape
import re,pandas as pd
def read(n):return pd.read_csv("p2/"+n+".csv")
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
h="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · L04P2 · Sequenze e inversioni</title>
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

.matrix th,.matrix td{text-align:center;padding:8px;font-size:14px}.matrix td:first-child{text-align:left;font-weight:bold}
h2{scroll-margin-top:15px}.cards div:first-child{border-top:4px solid #b55631}.cards div{border-top:4px solid #237466}
code{font-size:.92em}details p,details li{font-size:16px}.case{border-radius:8px;padding:18px;background:#e4efe9}
.detail{margin:0 0 25px}summary{cursor:pointer}details details{margin-left:6px}
@media print{.matrix td{print-color-adjust:exact}.scroll{overflow:visible}td,th{white-space:normal}}
</style></head>
<body><header><div><small>PERSEO ETF　/　L04P2　·　23 DIC 2026</small><h1>Le sequenze collettive non riducono i falsi cambi</h1>
<p>Nel decile A2 di Trade Republic, il modello completo passa dal 59,89% al 57,54% di accuratezza bilanciata rispetto al settore. Una divergenza fra gruppi emerge sul catalogo TR. L’effetto si indebolisce con controlli più severi.</p></div></header>
<nav><div><a href="#risultati">Risultati</a><a href="#seq">Sequenze</a><a href="#aree">Tre mercati</a><a href="#rete">Matrici</a><a href="#replica">Verifiche</a></div></nav>
<main><small>18 METODI　·　55.088 SEGNALI PER METODO　·　34 RINNOVI PER AREA</small>
<h2 id="risultati">Il costo dei cambi su TR</h2>
<p>Nelle 852 coppie di estremi consecutivi con direzione invariata, il settore S cambia segno 325 volte. Il modello X di L04P2 lo cambia 394 volte. Alcuni cambi correggono un errore, altri lo introducono.</p>
<div class="cards"><div><b>+47</b><span>errori introdotti in più</span></div><div><b>+22</b><span>correzioni in più</span></div><div><b>−27</b><span>inversioni esatte</span></div></div>
<p class="note">Le inversioni esatte richiedono entrambi i segni corretti sulle 584 coppie in cui il verso cambia davvero. Per estremi si intendono movimenti di almeno il 3% in venti sedute. A2 è il decile di ampiezza prevista da L03.</p>"""
read=lambda n:pd.read_csv("p2/"+n+".csv")
s=read('summary');a=read('annual');ev=read('events');solo=read('solo');risk=read('brier');bands=read('bands')
def summary(m,g='A2_dec'):return s[(s.m==m)&(s.g==g)].set_index('method')
markets=['TR','USA','EU']
side=lambda i,k:n(i.loc['S',k])+' → '+n(i.loc['X',k])
h+=table(['A2','BA S → X %','Falsi','Danni','Recuperi','Esatte'],[[m,fmt(t.loc['S','BA'])+' → '+fmt(t.loc['X','BA'])]+[side(t,k) for k in ['false','harm','fix','exact']] for m in markets for t in [summary(m)]])
h+="""
<p class="call"><b>Decisione</b> · Conservare il settore. Nessuno dei 270 panieri A2 soddisfa contemporaneamente i quattro margini puntuali. I panieri si sovrappongono e condividono le stime del catalogo.</p>
<h2 id="seq">Dove compare un segnale?</h2>
<p>Per ciascun ETF osserviamo il movimento del gruppo PCA, dei vicini correlati e dei ticker che in passato lo hanno preceduto di una o cinque sedute. Il riferimento è il segno dell’ultimo movimento estremo già chiuso.</p>
<div class="case"><b>Evento 8 · Dissenso negli ultimi dieci giorni</b>
<p>I gruppi che storicamente anticipano il ticker si muovono in direzione opposta all’ultimo estremo, mentre i vicini contemporanei proseguono nella stessa direzione. Sul catalogo TR osserviamo 467 inversioni in 1.230 coppie, pari al 37,97% contro il 34,39% fuori evento.</p>
<p>Il risultato varia con il peso dei mesi. Nel confronto a parità di data ogni mese conta allo stesso modo. Il divario si riduce se il confronto richiede anche lo stesso segno precedente e abbastanza osservazioni per gruppo.</p></div>"""
z=read('strata')
def sel8(scope,k):return z.query("m=='TR' and g=='cat' and scope==@scope and event==8 and min_n==@k").iloc[0]
rows=[]
for label,x in [('Stesso mese',ev.query("m=='TR' and g=='cat' and scope=='base' and event==8").iloc[0]),('Stesso mese e verso',sel8('extreme',1)),('Almeno cinque casi per parte',sel8('extreme',5)),('Scambi regolari, stesso verso',sel8('regular',1)),('Inclusi i movimenti piccoli',sel8('all_known',1))]:
    rows.append([label,n(x.dates),fmt(x.get('delta',x.get('paired')),True),fmt(x.lo6)+' a '+fmt(x.hi6)])
h+=table(['Catalogo TR','Mesi','Scarto in punti','Banda a 6 mesi'],rows)
h+="""
<p class="note">L’ultima riga misura l’evento utile in anticipo, cioè un’inversione di almeno il 3% su tutti gli esiti correnti disponibili, con precedente estremo. Le altre righe assumono che anche il nuovo movimento sia estremo. Il primo confronto era previsto dal piano. Gli altri sono verifiche aggiuntive.</p>
<h3>Se trasformiamo le sequenze in decisioni</h3>
<p>Il controllo esplorativo ha confrontato separatamente 16 regole. A impone l’inversione quando l’evento compare, V mantiene il verso precedente. Altrimenti resta il settore. Nessuna regola supera tutti i criteri con le bande corrette.</p>"""
t=solo[(solo.m=='TR')&(solo.g=='A2_dec')].set_index('rule')
h+=table(['TR A2','BA %','Falsi','Danni','Recuperi','Esatte'],[[l,fmt(t.loc[k,'BA'])]+[n(t.loc[k,f]) for f in ['false','harm','fix','exact']] for k,l in [('S','Settore'),('A8','Invertire sul dissenso'),('V4','Mantenere con due metà contrarie'),('V3','Mantenere quando il gruppo rientra')]])
h+='<p>V3 dimezza quasi i danni, ma i recuperi aumentano e le inversioni esatte diminuiscono. V4 riduce di uno i falsi cambi su TR, perdendo 13 inversioni esatte. Serve una verifica su date nuove.</p><h2 id="aree">Approfondisci per mercato</h2>'
eventnames=['Due metà concordi','Da concorde a contraria','Da contraria a concorde','Due metà contrarie','Anticipo con conferma','Anticipo senza conferma','Correlazione in calo e seconda metà contraria','Dissenso recente']
names=['Settore S','Gruppo PCA G di P1','Settore con PCA di P1','Frequenza passata B','Singolo ticker I','Sequenza PCA G8','Vicini C8','Anticipo L1','Anticipo L5','Tre reti NET','Medie AVG','Senza ordine ORD','Ritardi invertiti REV','Confronto principale X','Matrix Profile MP','Allineamento DTW','Frammenti SH','Singolo e PCA IG']
for m in markets:
    t=summary(m);d=t.loc['X']
    h+=f'<details class="detail"><summary>{m} · Otto sequenze, metodi e risultati</summary><p>{n(d.n)} osservazioni A2, {n(d.valid)} esiti disponibili, {n(d.ext)} estremi. {n(d.stable)} coppie a verso stabile, {n(d.reversed)} inversioni reali.</p>'
    for g,l in [('A2_dec','A2'),('cat','Catalogo')]:
        v=ev[(ev.m==m)&(ev.g==g)&(ev.scope=='base')]
        h+=f'<h3>{l} · Frequenza di inversione</h3>'
        h+=table(['Evento','Inversioni / casi','%','Δ data','Banda a 6 mesi'],[[str(e.event)+' · '+eventnames[e.event-1],n(e.reversed)+' / '+n(e.n),fmt(e.rate),fmt(e.paired,True),fmt(e.lo6)+' a '+fmt(e.hi6)] for e in v.itertuples()])
    h+='<p class="note">Δ data misura i punti di differenza rispetto agli altri ETF negli stessi mesi. Le prime quattro sequenze dividono le coppie attive. Le altre possono sovrapporsi. Un valore elevato con pochi casi può essere casuale.</p><h3>18 metodi su A2</h3>'
    v=risk[(risk.m==m)&(risk.g=='A2_dec')&(risk.scope=='base')].set_index('method')
    h+=table(['Metodo','BA %','Falsi','Danni','Esatte','Brier'],[[label,fmt(y.BA),n(y.false),n(y.harm),n(y.exact),('%.4f'%v.loc[y.Index,'brier']).replace('.',',') if y.Index in v.index else '—'] for label,y in zip(names,t.itertuples())])
    h+='<p class="note">Il Brier misura l’errore della probabilità di inversione sulle sole coppie attive. Più basso è meglio. BA è la media dei richiami dei rialzi e dei ribassi su tutti gli estremi valutabili, ponderati per data, famiglia e linea. I metodi di P1 non stimano questa probabilità.</p>'
    h+='<h3>Controllo annuale e perimetri</h3>'
    rows=[]
    for yr in [2024,2025,2026]:
        v=a[(a.m==m)&(a.g=='A2_dec')&(a.year==yr)].set_index('method')
        rows.append(['A2 '+str(yr),fmt(v.loc['S','BA']),fmt(v.loc['X','BA']),side(v,'harm'),side(v,'exact')])
    for g,l in zip(['cat','common','O_dec','O_10','F7'],['Catalogo','Comune ORIG','Decile ORIG','Primi dieci ORIG','Titolari F7']):
        v=summary(m,g);rows.append([l,fmt(v.loc['S','BA']),fmt(v.loc['X','BA']),side(v,'harm'),side(v,'exact')])
    h+=table(['Perimetro','BA S %','BA X %','Danni S → X','Esatte S → X'],rows)
    h+='<p class="note">Il 2026 si ferma al rinnovo di ottobre. Solo '+n(summary(m,'F7').loc['S','ext_pairs'])+' coppie estreme su F7.</p></details>'
h+='<h2 id="rete">Le matrici tra ticker</h2><p>Tre estratti reali per area dall’ultimo rinnovo. Le righe sono i ticker di destinazione. Nelle matrici con ritardo, ogni colonna è osservata una o cinque sedute prima della riga. Verde indica associazione positiva, arancio negativa. La diagonale è esclusa dai collegamenti.</p>'
v=pd.read_csv('privP2/matrices.csv')
for m in markets:
    f=v[v.m==m];h+=f'<details><summary>{m} · {f.date.iloc[0]}</summary>'
    for lag in (0,1,5):
        h+='<h3>'+{0:'Correlazione contemporanea',1:'Anticipo di una seduta',5:'Anticipo di cinque sedute'}[lag]+'</h3>'
        tmp=f[f.lag==lag];members=list(tmp.target.unique())
        grid=tmp.pivot(index='target',columns='source',values='corr').loc[members,members]
        def cell(x,i,j):
            color='20,119,105' if x>=0 else '189,82,43'
            return f'<span style="display:block;padding:5px;background:rgba({color},{min(.55,abs(x)*(.6 if not lag else 1.8)):.3f})">{fmt(x)}</span>' if i!=j else '—'
        h+=table(['Riga / colonna']+[str(i+1) for i in range(len(members))],[[str(i+1)+' · '+escape(t)]+[cell(x,i,j) for j,x in enumerate(grid.loc[t])] for i,t in enumerate(members)],'matrix')
    h+='</details>'
h+='<p class="note">I primi otto strumenti A2 con stima valida, in ordine di archivio, servono a mostrare il calcolo. Le reti operative della prova sono stimate su tutti gli idonei del mercato. Per i ritardi viene prima sottratta la media trasversale. Il colore è amplificato nelle due mappe con ritardo. I numeri delle colonne corrispondono alle righe.</p>'
h+='<h2 id="replica">Cronologia e verifica</h2>'
h+=paragraphs("""Ogni rinnovo usa 120 sedute per stimare correlazioni ed esposizioni. Le ultime 40 sedute alimentano otto blocchi di cinque giorni, separati dalla stima da un intervallo di venti sedute. Si usano solo esiti interamente conclusi. La formazione parte da aprile 2022 e la valutazione va da gennaio 2024 a ottobre 2026.
Il modello X stima la probabilità di inversione rispetto all’ultimo estremo noto. Sotto il 35% mantiene quel verso, sopra il 60% lo inverte, nella fascia intermedia o senza dati sufficienti usa il settore S. Su TR A2 il gruppo con rischio stimato alto registra il 39,18% di inversioni, contro il 42,09% del gruppo a basso rischio.
Le soglie richiedono meno falsi e meno danni, con perdite inferiori a 2 punti di BA e 5 punti di inversioni esatte. Verifica per anno escluso e su 10.000 campioni appaiati per blocchi di 3 e 6 mesi. Bande simultanee per il gruppo di misure indicato nel piano, senza correzione per l’intero storico del progetto.
La verifica indipendente conferma i collegamenti, la logistica principale e i confronti A2. Le serie sono ricostruite e già utilizzate in sviluppo. Una correlazione temporale non prova un rapporto di causa ed effetto. Nessuna simulazione di rendimento e nessun cambio operativo.""")
h+='</main><footer>'+md(Path('p2/README.md').read_text().splitlines()[4].split(' · [Replica]')[0])+'</footer></body></html>'
Path('Perseo_L04P2.html').write_text(h)

