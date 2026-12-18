"""One decision record per layer. Presentation is downstream of the frozen results."""
from pathlib import Path
import pandas as pd
import numpy as np
from html import escape
O=Path('et130')
u='https://github.com/AM1975MA/Test/blob/ff69d7efb234e7419b944406d088347dc387e85a/research/perseo_20261124/et/et130/'
cols=['id','tema','domanda','metrica','riferimento','variante','controllo','verso','casi','decisione','motivo','decimali']
cards=[
('L01','Disponibilità','Quali linee hanno un esito osservabile?','Errori sul catalogo (%)','Filtro ET87','Ultima chiusura fresca con ET87 o 100 differenze','ET87 con chiusura fresca','min','linee-mese','Conservare ET87','Il recupero aiuta TR e penalizza EU. In EU e TR entrano rispettivamente 24 e 373 linee-mese prive di stima ET87. Registrare la freschezza a parte. Avere i prezzi alle due date è solo un indizio di negoziabilità.',3),
('L02','Famiglie','Quale linea segue più da vicino la famiglia?','Errore assoluto medio (pb)','Rappresentante P01','Linea a distanza media minima nelle 63 sedute anteriori','Prima in ordine alfabetico','min','famiglie-mese','Verificare in TR','La linea più vicina alle altre riduce l’errore del 15,2% in TR. Esclusi i tre mesi migliori resta un vantaggio di 1,12 pb. In EU il vantaggio si annulla. Servono almeno tre linee. In USA le 171 coppie sono equidistanti dalla mediana.',3),
('L03','Ampiezza','Quanto è probabile uno scarto estremo?','Brier','Probabilità ET90','Correzione per fascia di probabilità, aggiornata ogni trimestre','Frequenza storica','min','linee-mese','Prima priorità di verifica','L’errore diminuisce del 3,18% in USA, 2,02% in EU e 3,35% in TR. La correzione migliora 24 mesi su 33, 24 su 34 e 22 su 33. Resta utile senza i tre mesi migliori, ma le bande simultanee non escludono sempre zero. Confrontarla su nuovi mesi con ET90 invariato.',5),
('L04','Segno','Se lo scarto è estremo, quanto è probabile che sia positivo?','Brier condizionato','Modello N di ET122','Selezione fra N, segno ET90, 50% e quattro medie','Probabilità 50%','min','estremi','Separare segno e ordine','L’alternativa migliora solo in EU, dove assegnare il 50% ha un errore ancora più basso. N ordina correttamente il 63,0% delle coppie EU a rischio simile in 17 mesi. Un ordine utile può convivere con probabilità imprecise. Conservare il test europeo sulle coppie.',5),
('L05','Entità','Quanto vale lo scarto medio nello scenario considerato?','Errore quadratico medio (pp²)','Stima scalata per volatilità','Scelta fra stima scalata, media storica e loro media per ciascuno scenario','Media storica per scenario','min','linee-mese','Isolare i ribassi TR','Sui soli ribassi forti l’errore scende dell’1,1% in USA, del 5,0% in EU e del 18,4% in TR. In TR resta un piccolo vantaggio senza i tre mesi migliori. Sui rialzi TR peggiora del 3,3%. Il risultato complessivo non giustifica una sostituzione comune.',3),
('L06','Incertezza','Quale fascia contiene l’80% degli scarti?','Punteggio di intervallo (pp)','Quantili scalati per volatilità','Scelta tra cinque fasce di ampiezza diversa','Quantili storici fissi','min','linee-mese','Conservare la fascia scalata','La taratura sceglie sempre di restringere la fascia del 10%. La copertura scende da 80,6% a 76,2% in USA, da 81,4% a 76,6% in EU e da 79,5% a 75,4% in TR. Il piccolo guadagno di punteggio USA ed EU è fragile.',3),
('L07','Graduatoria','Quale ordine distingue i forti rialzi dagli altri esiti?','AUC','ET90 sui rappresentanti','Scelta per AUC fra quattro ranghi e sei loro medie','Volatilità','max','rappresentanti-mese','Verificare in EU','In EU la variante supera ET90 e di poco ORIG, che vale 0,8098. In USA perde precisione. In TR sceglie sempre ET90. Il confronto include solo mesi con almeno un forte rialzo e almeno un altro esito.',4),
('L08','Rosa','Quanti rialzi forti restano nei primi dieci posti?','Posti con forte rialzo (%)','Primi dieci ET90','Dieci criteri scelti per la precisione della rosa','Primi dieci per volatilità','max','posti','Conservare ET90','In TR si passa da 103 a 105 rialzi e da 103 a 91 ribassi su 280 posti. In USA e in EU si perdono due rialzi per paniere. In EU sale l’AUC generale ma i rialzi nei primi dieci scendono da 48 a 46. Tenere separati i due obiettivi.',2),
('L09','Sostituzione','Quanto rende in più lo sfidante del titolare?','Errore quadratico medio (pp²)','Differenziale ET99','Scelta fra undici stime sulle medesime proposte','Differenziale nullo','min','proposte','Verificare ET111 negli USA','L’errore medio cala nei tre panieri, ma togliendo i tre mesi più favorevoli peggiora in tutti. In TR lo zero batte entrambe le stime. Negli USA cambiano 10 decisioni su 24. Sulle medesime 19 date dei tre panieri il vantaggio rimane solo negli USA.',3),
('L10','Costi','Quanto costa spostare il 10% della quota congiunta?','Errore assoluto medio (pb)','Preventivo ET96','Mediana su 63 scenari storici di apertura','Costo aggiuntivo nullo','min','trasferimenti','Conservare ET96','La variante è meno precisa in tutti e tre i panieri sui mesi locali. Sui 51 mesi comuni il risultato europeo si inverte di soli 0,000017 pb. Il confronto riguarda commissioni incrementali simulate all’apertura nei due versi del trasferimento.',6),
('L11','Dipendenza','Quale covarianza giornaliera avranno i titolari fino al rinnovo?','Errore quadratico medio (milioni di pb⁴)','63 sedute','Media delle covarianze a 63 e 126 sedute','Covarianza nulla','min','finestre','Vantaggio fragile','Rispetto a 63 sedute l’errore diminuisce del 6,61%, 6,43% e 1,74%. La sola finestra a 126 sedute fa meglio della media in USA. Senza i tre mesi più favorevoli il segno si inverte ovunque. I 18 rinnovi TR di 1–5 sedute sono troppo brevi per questa metrica.',2),
('L12','Dimensionamento','Quale quota rispetta ogni giorno il budget nominale?','Scarto assoluto medio (pb)','Coefficienti iniziali ET129','Quota giornaliera pari al peso nativo × 5,5% diviso la distanza dello stop','Pesi nativi','min','giornate-piano','Calcolo verificato','Il budget teorico è centrato in 6.722 giornate-piano contro 2.592. Il movimento medio dei pesi entro piano sale da 7,25 a 16,59 punti in USA, da 5,13 a 10,19 in EU e da 0 a 6,48 in TR. La formula non garantisce di contenere la perdita effettiva. Restano da misurare gli attriti della revisione giornaliera.',2),
('L13','Uscita','Quanto si evita a cinque sedute uscendo oggi?','Saldo netto sulla posizione (pb)','Regola F9','Allerta di mercato o accordo dei segnali F9 e R9','Mantenimento','max','eventi','Conservare F9 come confronto','Su 101 eventi la variante riduce le uscite effettive da 58 a 26. In TR il vantaggio svanisce togliendo i tre mesi migliori. In EU pesano appena sette mesi attivi. Occorre confrontare le uscite a pari frequenza.',2),
('L14','Rientro','Quanto si recupera rientrando dopo la stessa vendita?','Saldo netto sulla cassa (pb)','SHOCK_DEPTH','Rientro dopo recupero di metà perdita con trend favorevole','Cassa','max','eventi','Conservare SHOCK_DEPTH','A parità di uscita, il criterio di recupero porta da 84 a 44 rientri su 99 casi. Perde saldo medio in tutti i panieri. Migliora il peggior decile con minore esposizione. La scadenza è il primo rinnovo o la ventunesima seduta, se precedente.',2),
('L15','Esecuzione','Quanto distano i pesi eseguiti dal piano vincolato?','Distanza media dai pesi (pb)','Simulatore D2','Correzione dei residui alla stessa apertura','D2 senza interventi extra','min','piani','Precisione verificata','Solo 5 piani su 174 richiedono correzioni. Azzerare gli scarti comporta 10 ordini in più. Il costo aggiuntivo medio su tutti i piani è 0,013 / 0,055 / 0,081 pb. Tenere il controllo come verifica tecnica. La convenienza economica rimane aperta.',3)
]
meta=pd.DataFrame(cards,columns=cols).set_index('id')
markets=['USA','EU','TR']
s=pd.read_csv(O/'out/sintesi.csv').set_index(['layer','market'])
assert len(s)==47 and s.index.is_unique
def f(x,n,sign=False):
    if pd.isna(x):return '—'
    v=round(x,n)
    return (('+' if v>0 and sign else '')+f'{v:,.{n}f}').replace(',','~').replace('.',',').replace('~','.').replace('-','−')
def fmt(i,x,sign=False):
    return f(x/(1e6 if i=='L11' else 1),int(meta.loc[i].decimali),sign)
def mini(i,m):
    if (i,m) not in s.index:return 'n.d.'
    x=s.loc[i,m]
    return fmt(i,x.ref)+' → '+fmt(i,x.new)
def make_csv():
    lines=[]
    for i,r in meta.iterrows():
        for m in markets:
            it=dict(layer=i,tema=r.tema,domanda=r.domanda,metrica=r.metrica,preferibile=r.verso,paniere=m,rif=r.riferimento,variante=r.variante,controllo=r.controllo,casi=r.casi,decisione=r.decisione,lettura=r.motivo)
            if (i,m) in s.index:
                x=s.loc[i,m]
                it.update(primo_mese=x['first'],ultimo_mese=x['last'],mesi=int(x.months),numero=int(x.n),mesi_migliori=int(x.better))
                for k,v in zip(['riferimento','nuovo','semplice','vantaggio','vantaggio_senza_3','inf95_blocco6','sup95_blocco6'],['ref','new','simple','gain','omit3','lower','upper']):
                    it[k]=x[v]/(1e6 if i=='L11' else 1)
            else:it.update(mesi=0,numero=0,decisione='Nessuna famiglia con almeno tre linee')
            lines.append(it)
    df=pd.DataFrame(lines)
    assert len(df)==45
    df.to_csv(O/'Perseo_ET130_layer.csv',index=False,encoding='utf-8-sig',decimal=',',sep=';',float_format='%.10g')
def html(i,r):
    n=int(i[1:]); group=['Dati','Stime','Scelte','Rischio e operazioni'][0 if n<3 else 1 if n<7 else 2 if n<10 else 3]
    rows=''; info=''
    for m in markets:
        if (i,m) not in s.index:
            rows+='<tr><th>USA</th><td colspan="5">Nessuna famiglia idonea</td></tr>'
            continue
        x=s.loc[i,m];g=x.gain; d='plus' if g>1e-12 else 'minus' if g< -1e-12 else ''
        rows+=f'<tr><th>{m}</th><td>{int(x.months)}</td><td>{fmt(i,x.ref)}</td><td><strong>{fmt(i,x.new)}</strong></td><td class="{d}">{fmt(i,g,True)}</td><td>{fmt(i,x.omit3,True)}</td></tr>'
        band='descrittivo' if pd.isna(x.lower) else f'[{fmt(i,x.lower,True)} / {fmt(i,x.upper,True)}]'
        info+=f'<p><b>{m}</b> · {f(x.n,0)} {r.casi} · controllo {fmt(i,x.simple)} · {band}</p>'
    arrow='↓' if r.verso=='min' else '↑'
    return f'''<details class="record" data-group="{group}" id="{i}" {'open' if i=='L03' else ''}>
    <summary><span class="code">{i}</span><span class="name"><small>{r.tema}</small>{r.domanda}</span><span class="badge">{r.decisione}</span></summary>
    <div class="inner"><p class="note">{r.motivo}</p>
    <div class="methods"><div><small>Riferimento</small>{r.riferimento}</div><div><small>Variante</small>{r.variante}</div></div>
    <h3>{arrow} {r.metrica} · {'più basso' if arrow=='↓' else 'più alto'} è meglio</h3>
    <div class="overflow"><table><thead><tr><th>Area</th><th>Mesi</th><th>Prima</th><th>Dopo</th><th>Vantaggio</th><th>Senza 3</th></tr></thead><tbody>{rows}</tbody></table></div>
    <div class="info"><b>Controllo semplice</b> · {r.controllo}<br>Campione, controllo e banda simultanea al 95% del vantaggio a sei osservazioni{info}</div>
    </div></details>'''
def build():
    make_csv()
    h="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · ET130 · Le 15 domande</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f6f3;color:#132e35;font:16px/1.53 system-ui,sans-serif;font-variant-numeric:tabular-nums}main,header>div{max-width:980px;margin:auto;padding:28px 34px}header{background:#102e36;color:#fff}header>div{padding-top:32px;padding-bottom:38px}header .top{display:flex;justify-content:space-between;color:#91dfce;letter-spacing:1.9px;font-weight:650;font-size:12px}h1{font-size:clamp(30px,5vw,47px);line-height:1.12;letter-spacing:-.04em;margin:28px 0 16px}header p{max-width:750px;color:#dfeeed;font-size:17px;margin:0}h2{font-size:22px;letter-spacing:-.02em;margin:0 0 8px}h3{font-size:15px;margin-bottom:8px}a{color:#036c63;text-underline-offset:3px}p{margin:8px 0 18px}.pull{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin:17px 0}article{background:#e2eeea;padding:13px 17px;border-radius:8px}article span{font-size:13px;color:#3f5b5e}article b{display:block;color:#07695e;font-size:30px;font-weight:650;letter-spacing:-1px}nav{display:flex;flex-wrap:wrap;gap:7px;margin:14px 0}button{font:inherit;font-size:14px;cursor:pointer;background:white;color:#193e42;border:1px solid #afc5c6;border-radius:24px;padding:7px 14px}button:hover,button[aria-pressed=true]{background:#194f52;color:white;border-color:#194f52}#all{margin-left:auto;border-radius:6px}details{background:white;border:1px solid #d5dfdd;border-radius:9px;margin:9px 0}summary{display:grid;align-items:center;grid-template-columns:46px 1fr minmax(0,auto) 12px;gap:14px;list-style:none;padding:17px 19px;cursor:pointer}summary::-webkit-details-marker{display:none}summary:after{content:'+';font-size:20px;color:#117064}details[open] summary:after{content:'−'}details[open] summary{border-bottom:1px solid #dce5e2}details[open]{border-color:#7faca3}nav[hidden]{display:none}.code{align-self:center;color:#09685d;font:600 16px ui-monospace,monospace}.name{font-weight:620;line-height:1.32}.badge{color:#295654;background:#edf3f0;font-weight:560;font-size:13px;padding:5px 10px;border-radius:5px}small{display:block;font-size:11px;color:#496567;letter-spacing:1px;text-transform:uppercase;font-weight:650;margin-bottom:4px}.inner{padding:10px 24px 21px}.note{font-size:16px;max-width:790px}.methods{display:grid;grid-template-columns:1fr 1.5fr;gap:25px;padding:15px 0;border-top:1px solid #d9e3df;font-size:15px}.methods small{color:#07695e}.overflow{overflow-x:auto}table{width:100%;border-collapse:collapse;white-space:nowrap}th,td{text-align:right;border-bottom:1px solid #e6ebeb;padding:9px 10px}th:first-child{text-align:left}thead th{background:#f1f5f3;color:#415c5f;font-size:13px}td{font-size:15px}.info,footer,.hint{color:#476267;font-size:14px}.info{margin-top:14px}.info p{margin:2px 0}.plus{color:#007165;font-weight:640}.minus{color:#9e3f25}footer{margin-top:26px;padding-top:20px;border-top:1px solid #afc5c6}strong{font-weight:650}.sub{margin-top:32px}
@media(max-width:680px){main,header>div{padding:22px 15px}article{padding:9px 10px}.pull{gap:6px}article b{font-size:21px}article span{font-size:12px}summary{grid-template-columns:37px 1fr 12px;gap:8px;padding:13px 11px}.code{font-size:14px}.badge{grid-column:2;justify-self:start;font-size:12px}summary:after{grid-column:3;grid-row:1}.inner{padding:8px 12px 15px}.methods{grid-template-columns:1fr;gap:8px}.info p{margin-top:7px}td,thead th,tbody th{font-size:13px;padding:7px}button{padding:6px 10px}#all{margin-left:0}header .top{font-size:10px;letter-spacing:1.15px}}
@media print{body{background:white}main{padding:0}nav{display:none}details{break-inside:avoid}header{color:#102e36;background:white}header p,header .top{color:#102e36}details[hidden]{display:block}}
</style>
<header><div><div class="top"><span>PERSEO &nbsp; / &nbsp; ET130</span><span>18 DICEMBRE 2026</span></div><h1>Una domanda per ogni layer</h1><p>Quindici confronti su USA, Europa e Trade Republic. La stima dei movimenti estremi migliora nei tre panieri. Prevederne il segno rimane il problema aperto.</p></div></header>
<main><h2>Quanto migliora la probabilità di un estremo?</h2>
<p>Riduzione dell’errore di Brier rispetto a ET90, a parità di mese e di ETF. Un estremo è uno scarto di almeno cinque punti percentuali, in più o in meno, dalla mediana dei rappresentanti.</p>
<div class="pull">"""
    for m in markets:
        x=s.loc['L03',m]
        h+=f'<article><small>{m}</small><b>−{f(100*x.gain/x.ref,2)}%</b><span>{x.better} mesi su {x.months}</span></article>'
    h+="""</div><p class="hint">Il conteggio indica i mesi in cui la variante ha ridotto l’errore. Il vantaggio è ancora incerto dopo la correzione per i confronti multipli. UNICA resta il riferimento. Nessun nuovo conto simulato.</p>
<h2 class="sub">Esamina il singolo confronto</h2><p class="hint">Apri una domanda per vedere la variante e il confronto. Un vantaggio positivo favorisce la variante. La colonna “Senza 3” toglie i tre mesi più favorevoli del paniere.</p>
<nav hidden aria-label="Filtra i layer"><button aria-pressed="true">Tutti</button><button>Dati</button><button>Stime</button><button>Scelte</button><button>Rischio e operazioni</button><button id="all">Apri tutti</button></nav>
"""+''.join(html(i,r) for i,r in meta.iterrows())
    h+="""
<footer><h2>Come leggere i risultati</h2><p>EU indica l’Europa e TR indica Trade Republic. Le misure sono medie dei mesi osservabili per ciascun mercato. L03–L09 usano il periodo gennaio 2024 – ottobre 2026, con ultimo mese utile variabile. A inizio trimestre la regola sceglie in base agli esiti già maturati dal 2022. I moduli a parametri fissi usano tutti i casi disponibili da gennaio 2022. Le date non coincidono sempre fra mercati.</p>
<p>Il Brier misura l’errore quadratico di una probabilità. L’AUC misura quanto spesso la graduatoria mette un evento positivo sopra un altro esito. Un punto percentuale (pp) vale 100 punti base (pb). L11 riporta l’errore in milioni di pb⁴. Le percentuali nelle schede sono variazioni relative o frequenze come indicato. I vantaggi in tabella mantengono le unità della metrica.</p>
<p>Le bande al 95% coprono insieme i 38 confronti primari con almeno 24 mesi e differenze variabili. Sono stimate su 12.000 ricampionamenti per blocchi di sei osservazioni e verificate anche a tre e dodici. Nessuna nuova variante predittiva supera tutti i criteri nei tre mercati. Il calcolo giornaliero e il riallineamento dei pesi dimostrano precisione tecnica. La convenienza economica resta da verificare.</p>
<p>Ricerca interna su dati storici già esaminati. I prezzi originali, le rettifiche, la negoziabilità e i rendimenti totali non sono certificati. Commissioni ed esecuzioni sono simulate. Il budget di rischio indica una perdita teorica alla barriera, senza garanzia sulla perdita effettiva.</p>"""
    h+=f'<p><a href="{u}out/sintesi.csv">Misure dei layer e diagnosi F7</a> · <a href="{u}out/comuni.csv">Mesi comuni</a> · <a href="{u}out/bande.csv">Bande</a> · <a href="{u}out/incroci.csv">Incroci</a></p>'
    h+="""</footer></main>
<script>
const nav=document.querySelector('nav'),cards=[...document.querySelectorAll('details')],toggle=document.querySelector('#all');
nav.hidden=false;
function refresh(){toggle.textContent=cards.every(c=>c.hidden||c.open)?'Chiudi tutti':'Apri tutti'}
function filter(b){nav.querySelectorAll('button:not(#all)').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));cards.forEach(c=>c.hidden=b.textContent!=='Tutti'&&c.dataset.group!==b.textContent);refresh()}
nav.querySelectorAll('button:not(#all)').forEach(b=>b.onclick=()=>filter(b));
toggle.onclick=()=>{const v=cards.some(c=>!c.hidden&&!c.open);cards.forEach(c=>{if(!c.hidden)c.open=v});refresh()};
cards.forEach(c=>c.ontoggle=refresh);
let state=[];
window.onbeforeprint=()=>{state=cards.map(c=>[c.open,c.hidden]);cards.forEach(c=>{c.open=true;c.hidden=false})};
window.onafterprint=()=>{cards.forEach((c,i)=>{[c.open,c.hidden]=state[i]});refresh()};
</script></html>"""
    (O/'Perseo_ET130.html').write_text(h)
if __name__=='__main__':build()
