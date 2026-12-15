"""Genera un rapporto italiano autonomo dai CSV, senza rete o JavaScript."""
from pathlib import Path
from html import escape
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parent
def read(n):
    return pd.read_csv(root/'out'/(n+'.csv'))
def num(v,k=2,sign=False):
    if not np.isfinite(v):return '—'
    return ('{0:{1}.{2}f}'.format(v*100,'+' if sign else '',k)).replace('.',',').replace('-','−')
def pct(v,k=2):return num(v,k)+'%'
def diff(v):return num(v,2,True)
def cd(x):return pct(x.cagr)+' / '+pct(x.mdd)
def tab(head,body,key=()):
    r='<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head)+'</tr></thead><tbody>'
    for a in body:
        assert len(a)==len(head)
        r+='<tr'+(' class="imp"' if a[0] in key else '')+'>'+''.join('<td>'+str(v)+'</td>' for v in a)+'</tr>'
    return r+'</tbody></table></div>'
def details(title,content):return '<details><summary>'+title+'</summary>'+content+'</details>'
def h(title,txt):return '<h2>'+title+'</h2><p>'+txt+'</p>'
markets=['USA','EU','TR']
nm={'USA':'USA','EU':'Europa','TR':'Trade Republic'}
short={'USA':'USA','EU':'Europa','TR':'TR'}
def name(k):return {'Solo':'Solo','90_10':'90/10','2su3':'66,7/33,3','Cash':'Quote extra in cassa','Statico':'Peso medio ex post','Storico':'Senza segnali','MediaPesi':'Media pesi','Due':'Al massimo due','Diretto':'Senza filtro'}.get(k,k.replace('_','/'))
rules=['E14','Solo','90_10','Margine']
allr=['E14','Solo','90_10','80_20','75_25','70_30','2su3','60_40','50_50','70_20_10','60_20_20']
models=['Margine','Storico','Diretto','Due','MediaPesi','Protezione','Crescita','Cash','Statico']
D=read('conti').set_index(['market','start','scenario','rule'])
def score(m,r,y=2024,c='base'):return D.loc[(m,y,c,r)]
def cross(rules,y=2024,c='base'):
    return tab(['Strategia','USA','Europa','TR'],[[name(r)]+[cd(score(m,r,y,c)) for m in markets] for r in rules],['Margine'])
S=read('scelte').query('model=="Margine"')
P=read('piani').query('rule=="Margine" and start==2024 and first')
F=read('previsioni').query('rule=="E14"')
V=read('valore').set_index(['market','start','rule'])
T=read('momento').set_index('market')
B=read('bande').query('block==6').set_index(['market','reference'])
H=read('capacita').query('block==6').set_index(['market','measure'])
A=read('annuali').query('scenario=="base"').set_index(['market','start','rule','year'])
C=read('cassa').query('scenario=="base" and rule=="90_10"').set_index(['market','mode'])
G=read('comune').query('scenario=="base" and start==2024').set_index(['market','mode','rule'])
R=read('robustezza').set_index(['market','reference'])
Q=read('taglio').set_index(['market','rule'])
L=read('mensili').query("start==2024 and scenario=='base'").set_index(['market','rule','month'])
dates=sorted(S.month.unique())
assert len(dates)==34 and len(P)==len(S)==102
out=['''<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Perseo | Quanto vale il secondo ETF?</title><style>
*{box-sizing:border-box}body{margin:0;background:#f4f6f7;color:#122f40;font:16px/1.53 system-ui,sans-serif}main{max-width:1080px;margin:auto;background:white;padding:clamp(16px,4vw,48px)}
header{background:#102f40;color:#fff;padding:clamp(21px,4vw,44px);border-radius:16px}header b{font-size:.77rem;letter-spacing:1.6px;color:#93e5d4}h1{font-size:clamp(29px,5vw,47px);letter-spacing:-.04em;line-height:1.1;margin:.4em 0}header p{font-size:1.08rem;color:#deeff6;margin-bottom:0}
h2{font-size:clamp(21px,3vw,27px);line-height:1.24;letter-spacing:-.02em;margin-top:1.65em;margin-bottom:.3em}h3{margin:20px 0 7px}p{margin:.5em 0 1em;max-width:91ch}small,.hint{color:#516978;font-size:.88rem}nav{display:flex;flex-wrap:wrap;gap:8px;margin:17px 0}a{color:#055c64}nav a{font-size:.89rem;font-weight:650;text-decoration:none;background:#edf5f4;border-radius:6px;padding:7px 12px}
.scroll{overflow:auto;max-height:70vh;margin-bottom:13px;border:1px solid #dfe7ea;border-radius:9px}table{border-collapse:separate;border-spacing:0;width:100%;font-size:.90rem;line-height:1.35;font-variant-numeric:tabular-nums}th,td{text-align:right;white-space:nowrap;padding:10px 12px;border-bottom:1px solid #e6edef}th{font-weight:620;background:#e9f1f5;position:sticky;top:0;z-index:2}th:first-child,td:first-child{position:sticky;left:0;text-align:left;font-weight:620}th:first-child{z-index:3}td{background:#fff}tr:nth-child(even) td{background:#f8fafb}tr.imp td{background:#e2f5ef;color:#006157;font-weight:700}tr:hover td{background:#fdf1dd}
details{border-top:1px solid #d8e4e6;padding:10px 0}summary{cursor:pointer;color:#006561;font-weight:680;padding:.3em 0}details[open] summary{margin-bottom:10px}aside{background:#fff6e8;border-left:4px solid #cb852e;padding:15px 20px;margin:20px 0;border-radius:4px}aside p:last-child{margin:0}
.band{display:grid;grid-template-columns:repeat(34,1fr);gap:2px;height:40px;margin:6px 0 9px}.band span{background:#d9eae8;display:flex;align-items:flex-end;border-radius:2px;overflow:hidden}.band i{display:block;width:100%;background:#16786c}.band .solo{background:#143e57}.band span:nth-child(13),.band span:nth-child(25){border-left:2px solid #e2a04b}.years{display:grid;grid-template-columns:12fr 12fr 10fr;font-size:.77rem;color:#516978}
svg{display:block;width:100%;height:auto}.plot{min-width:540px}.legend{font-size:.87rem;display:flex;gap:14px;flex-wrap:wrap}footer{margin-top:27px;border-top:1px solid #ccd9df;padding-top:20px;color:#526772;font-size:.86rem}
@media print{body{font-size:11pt}main{padding:0}table{font-size:8pt}th,td{padding:4px}nav{display:none}.scroll{max-height:none;overflow:visible}h2,summary{break-after:avoid}tr,aside,svg{break-inside:avoid}}
</style></head><body><main id="inizio"><header><b>PERSEO &nbsp; / &nbsp; ET32–34 &nbsp; · &nbsp; 15 DIC 2026</b>
<h1>Quanto vale il secondo ETF?</h1><p>Il secondo ETF ha attenuato le perdite nei mesi difficili. I segnali usati finora non hanno indicato con sufficiente affidabilità quando conveniva comprarlo.</p></header>
<nav><a href="#scelte">Pesi mensili</a><a href="#valore">Costo e protezione</a><a href="#eu">Il caso europeo</a><a href="#test">Capacità predittiva</a><a href="#conti">Conti e anni</a><a href="#metodo">Metodo</a></nav>
<p><strong>Decisione di ricerca.</strong> Conservare UNICA come strategia ufficiale ed E14 con Freno ET08 come candidata. Tenere il solo favorito e il 90/10 come confronti. Nessun aggiornamento operativo.</p>''']
add=out.append
add(h('Il confronto sullo stesso periodo','Gennaio 2024 – ottobre 2026, 34 mesi di simulazione con previsioni costruite solo sul passato. Ogni cella indica <b>CAGR / massimo calo dal picco</b>. Il CAGR è la crescita composta annua. I cali sono misurati tra aperture.'))
add(cross(rules))
add('<p class="hint">Solo investe sul favorito. Il 90/10 assegna il 10% al secondo. E14 assegna al favorito due terzi o il 75%. Margine sceglie ogni mese tra undici alternative, comprese due a tre ETF. I pesi indicano il piano prima di riserve, limiti, sospensioni e stop.</p>')
add('<aside><b>Il confronto più vicino è su Trade Republic.</b> Margine ha ceduto 0,83 punti di CAGR al solo favorito e ridotto di 3,40 punti il calo massimo. Rispetto al 90/10 ha guadagnato appena 0,03 punti annui. Con costi e ritardo combinati perde 2,06 punti annui rispetto al 90/10. In Europa ha reso meno di E14 con un calo massimo più profondo di 4,39 punti.</aside>')
add('<section id="scelte">'+h('39 piani con un ETF, 63 con due, nessuno con tre','Ogni barra mostra il peso iniziale del favorito. Il blu pieno indica il 100%, il verde una coppia. La parte chiara è la quota del secondo. Le linee verticali separano gli anni.'))
for m in markets:
    u=P[P.market==m].sort_values('month')
    z=T.loc[m]
    add(f'<b>{nm[m]}</b> · {int(z.single)} singoli e {int(z.pair)} coppie · favorito medio {pct(z.avg_a,1)}')
    add('<div class="band">'+''.join(f'<span title="{x.month} · {escape(x.fav)} {pct(x.a,1)}"><i class="{"solo" if x.b==0 else "pair"}" style="height:{x.a*100:.3f}%"></i></span>' for x in u.itertuples())+'</div>')
add('<div class="years"><span>2024</span><span>2025</span><span>2026 · gennaio–ottobre</span></div>')
add('<p>In 49 dei 102 piani Margine ha mantenuto la formula E14. In 38 di questi il candidato alternativo aveva ottenuto un punteggio maggiore, con conferme insufficienti nei ricampionamenti. Il 90/10 esplicito è stato scelto una sola volta. L’unica proposta a tre ETF, 70/20/10, è stata scartata dal filtro.</p>')
for m in markets:
    a=S[S.market==m].set_index('month')
    b=P[P.market==m].set_index('month')
    f=F[F.market==m].set_index('month')
    rows=[]
    for mo in dates:
        x=a.loc[mo];y=b.loc[mo];q=f.loc[mo]
        rows.append([mo,escape(x.fav),escape(x.other),pct(y.a,1),pct(y.b,1),name(x.choice),name(x.proposed),
            pct(x.support,1) if x.proposed!='E14' else '—',pct(q.p_fav,1),'Sì' if q.win_fav else 'No',
            pct(np.expm1(L.loc[(m,'Margine',mo),'logret'])),pct(np.expm1(L.loc[(m,'Solo',mo),'logret']))])
    add(details(nm[m]+' · 34 decisioni', '<p class="hint">Scorrere a destra per le altre colonne. Il sostegno misura quante repliche preferiscono la proposta a E14. P indica la probabilità stimata che il favorito renda più del secondo al lordo fino al piano successivo. Le ultime due colonne riportano i saldi percentuali netti del mese civile sui conti autonomi. Il piano può iniziare dopo la prima apertura mensile.</p>'+tab(['Mese','Favorito','Secondo','Peso 1','Peso 2','Scelta','Proposta','Sostegno','P favorito','Verificato','Margine','Solo'],rows)))
add('</section><section id="valore">'+h('Quanto si paga per la protezione','Per ognuno dei 58 piani da gennaio 2022, riparto dallo stesso saldo, posizioni, picchi e blocchi di E14. Confronto la coppia E14 con il solo favorito fino al piano successivo. Un minimo migliore indica una perdita più contenuta rispetto al saldo iniziale. Tutte le differenze sono in punti percentuali medi per piano.'))
rows=[]
for m in markets:
    x=V.loc[(m,2022,'E14')]
    rows.append([nm[m],diff(x.ret),diff(x.minimum),int(x.deep_n),diff(x.deep_floor),diff(x.deep_ret)])
add(tab(['Paniere','Δ saldo finale','Δ minimo','Casi difficili','Δ minimo nei casi','Δ finale nei casi'],rows))
add('<p class="hint">Nei casi difficili il portafoglio Solo è passato sotto il −5% almeno una volta alle aperture. Il filtro è possibile solo a posteriori. Il minimo dal piano e il massimo calo da un picco misurano rischi diversi. I piani partono sempre dal conto E14 e i loro differenziali non si possono concatenare.</p>')
rows=[]
for m in markets:
    u=C.loc[(m,'pieno')];cash=C.loc[(m,'cash')]
    rows.append([nm[m],cd(u),cd(cash),diff(u.cagr-cash.cagr),diff(u.mdd-cash.mdd)])
add('<h3>Il 10% nel secondo ETF o in liquidità?</h3><p>Conti autonomi da gennaio 2022 con le stesse regole sul favorito e la stessa quota programmata del 90%. Nel controllo la parte destinata al secondo resta liquida e infruttifera.</p>')
add(tab(['Paniere','90/10','90 + liquidità','Δ CAGR (pp)','Δ MaxDD (pp)'],rows))
add('<p>Il secondo ha aggiunto crescita rispetto alla cassa su tutti e tre i panieri. Ha migliorato il massimo calo rispetto alla cassa solo in Europa. Una parte della protezione viene dal ridurre la quota del favorito.</p></section>')
add('<section id="eu">'+h('Europa · lo stesso ETF con due date di ingresso','Il 12 giugno 2024 i due conti osservavano IBCJ.DE. Per la coppia era sotto osservazione dal 1° marzo come secondo ETF. Per Solo il conteggio partiva dal 2 maggio, quando era diventato favorito. La protezione si attivava dopo un rialzo dell’8% e un successivo calo superiore all’8% dal massimo.'))
w=read('memoria').iloc[0]
rows=[]
for tag,label in [('pair','Coppia'),('solo','Solo')]:
    start=w['basis_'+tag];peak=w['peak_'+tag]
    rows.append([label,w['watched_'+tag],num(start/100,3),num(peak/100,3),pct(peak/start-1),pct(w.prev/peak-1),'Sospeso' if w['pair_break' if tag=='pair' else 'solo_break'] else 'Ammesso'])
add(tab(['Monitoraggio','Dal','Base','Massimo','Rialzo','Discesa','Stato'],rows))
add('<p>Il piano della coppia ha escluso il favorito dal 12 al 19 giugno per sei sedute. Basta applicare a Solo la storia dei due titoli, anche senza investire nel secondo, perché il calo massimo europeo passi da −19,77% a −22,87%. Il minimo cade il 5 agosto in entrambi i casi. Nel controllo al 99,9% il picco di riferimento si sposta dal 15 luglio all’8 marzo.</p>')
rows=[]
for m in markets:
    one=G.loc[(m,'memoria50','Solo')];pair=G.loc[(m,'memoria50','90_10')]
    rows.append([nm[m],cd(score(m,'Solo')),cd(one),cd(pair),diff(pair.cagr-one.cagr),diff(pair.mdd-one.mdd)])
add('<h3>Confronto con regole uniformi · 34 mesi</h3><p>Questo controllo successivo mantiene entrambi i nomi sotto osservazione anche con un peso del 100% sul favorito. Applica anche il limite del 50% al superstite quando il compagno è sospeso. I numeri a destra sottraggono il 100/0 uniforme dal 90/10.</p>')
add(tab(['Paniere','Solo originale','100/0 uniforme','90/10','Δ CAGR (pp)','Δ MaxDD (pp)'],rows))
add('<aside>Con il medesimo monitoraggio il 10% destinato al compagno riduce la profondità del massimo calo nei tre mercati. Il costo in rendimento è molto diverso tra i mercati. Questo controllo è esplorativo e non modifica il risultato principale.</aside></section>')
add('<section id="test">'+h('I segnali riconoscono i mesi giusti?','Misuro la riduzione percentuale dell’errore contro la media storica ricalcolata ogni mese. Un segno positivo indica un miglioramento. Le prime due colonne valutano le alternative rispetto a Solo. Le altre due misurano l’accuratezza delle probabilità con il punteggio di Brier.'))
cols=['Rendimento','Protezione','Favorito','Solo']
add(tab(['Paniere','Saldo','Minimo','Favorito batte il secondo','Solo batte E14'],[[nm[m]]+[diff(H.loc[(m,r),'est'])+'%' for r in cols] for m in markets]))
add('<p>La stima della probabilità che il favorito batta il compagno peggiora su tutti i panieri. Negli USA il favorito vince in 7 casi su 11 con probabilità stimata sopra il 60% e in 15 su 23 nella fascia centrale. I due gruppi sono troppo piccoli per trarne una soglia affidabile.</p>')
rows=[[nm[m],str(int(T.loc[m,'beats']))+' / 33',diff(T.loc[m,'versus_static']),diff(score(m,'Margine').cagr-score(m,'Storico').cagr),diff(score(m,'Margine').cagr-score(m,'90_10').cagr)] for m in markets]
add(tab(['Paniere','Rotazioni battute','Δ vs peso medio','Δ vs senza segnali','Δ vs 90/10'],rows))
add('<p class="hint">Differenze di CAGR in punti. Le rotazioni cambiano il mese di applicazione della stessa sequenza di regole, mantenendo i mercati in sincronia. Sono controlli a posteriori, come il peso medio statico. Il modello senza segnali usa solo la media degli esiti maturati, con gli stessi filtri.</p>')
def band(v):return diff(v.est)+' ['+diff(v.lo)+' · '+diff(v.hi)+']'
add(details('Intervalli simultanei al 95%', '<p>Blocchi circolari di sei mesi sincronizzati tra i panieri, 12.000 campioni. Le 12 misure predittive e i 9 confronti economici costituiscono due famiglie separate. Tutti gli intervalli principali comprendono zero.</p>'+tab(['Riduzione errore (%)','USA','Europa','TR'],[[r]+[band(H.loc[(m,r)]) for m in markets] for r in cols])+tab(['Margine meno','USA','Europa','TR'],[[name(r)]+[band(B.loc[(m,r)]) for m in markets] for r in ['E14','Solo','Storico']])+'<p class="hint">La seconda tabella usa la differenza di rendimento logaritmico mensile moltiplicata per 12 e per 100. Con blocchi di tre mesi tutti gli intervalli includono ancora zero. Con blocchi di dodici emergono un peggioramento della stima del minimo in Europa e un vantaggio economico negli USA rispetto alla regola senza segnali. Nessuno dei due risultati è stabile al variare della lunghezza del blocco. Le bande descrivono i conti osservati e non incorporano tutta la ricerca svolta in precedenza.</p>'))
add('</section><section id="conti">'+h('Conti autonomi e sensibilità','Le curve partono da 100 alla prima apertura del 2024. Ogni linea include gli ordini e gli stop della propria strategia. La scala verticale varia tra i tre grafici.'))
colors=['#586679','#1956af','#bc5915','#008270']
def chart(m):
    svg='<div class="scroll"><svg class="plot" role="img" aria-label="Valore dei quattro conti a ogni fine mese nel paniere '+nm[m]+'" viewBox="0 0 790 262" xmlns="http://www.w3.org/2000/svg">'
    ys=[np.r_[100,100*np.exp(np.cumsum([L.loc[(m,r,mo),'logret'] for mo in dates]))] for r in rules]
    step=50 if m=='EU' else 150
    lim=step*np.ceil(np.max(ys)/step)
    def x(i):return 55+i*707/34
    def y(a):return 223-202*a/lim
    for v in np.arange(0,lim+1,step):
        svg+=f'<path d="M55 {y(v)} H762" stroke="#dce6e9"/><text x="44" y="{y(v)+4}" fill="#536976" font-size="12" text-anchor="end">{int(v)}</text>'
    for i,lab in [(0,'Gen 24'),(12,'Gen 25'),(24,'Gen 26'),(34,'Ott 26')]:
        svg+=f'<path d="M{x(i)} 20 V223" stroke="#dce6e9"/><text x="{x(i)}" y="245" text-anchor="middle" fill="#536976" font-size="12">{lab}</text>'
    for r,vals,col in zip(rules,ys,colors):
        pts=' '.join(f'{x(i):.2f},{y(a):.2f}' for i,a in enumerate(vals))
        svg+=f'<polyline points="{pts}" stroke="{col}" fill="none" stroke-width="{3 if r=="Margine" else 2}" stroke-linejoin="round"><title>{name(r)}</title></polyline>'
        for i,v in enumerate(vals):
            svg+=f'<circle cx="{x(i)}" cy="{y(v)}" r="2" fill="{col}"><title>{name(r)} · {dates[i-1] if i else "inizio"} · {num(v/100,1)}</title></circle>'
    return '<div class="legend">'+''.join(f'<b style="color:{c}">● {name(r)} &nbsp;{num(a[-1]/100,1)}</b>' for r,c,a in zip(rules,colors,ys))+'</div>'+svg+'</svg></div>'
for m in markets:
    add('<h3>'+nm[m]+'</h3>'+chart(m))
    body=''
    for y in (2024,2022):
        test=rules if y==2024 else allr
        body+=f'<p><b>Partenza delle varianti nel {y}.</b> Il 2026 copre dieci mesi, fino all’apertura del 2 novembre.</p>'
        body+=tab(['Regola']+[str(i) if i<2026 else '2026 · 10m' for i in range(y,2027)]+['CAGR','MaxDD','Ordini','Stop'],[[name(r)]+[pct(A.loc[(m,y,r,i),'ret']) for i in range(y,2027)]+[pct(score(m,r,y).cagr),pct(score(m,r,y).mdd),int(score(m,r,y).orders),int(score(m,r,y).stops)] for r in test],['Margine'])
    add(details(nm[m]+' · rendimenti anno per anno e operazioni',body))
add(details('Pesi fissi · 58 mesi dal 2022',cross(allr,2022)))
add(details('Tutte le alternative · 34 mesi dal 2024','<p>Crescita assegna valore zero alla protezione, Protezione le assegna valore uno. Media pesi fa la media delle proposte nei ricampionamenti. Il controllo senza filtro adotta la proposta principale anche se poco stabile.</p>'+cross(allr+models)))
body=''
for case,lab in [('cost','30 punti base per lato'),('lag','Ritardo di una seduta'),('joint','30 punti base, ritardo e altri 10 punti base sugli stop')]:
    body+='<p><b>'+lab+'</b></p>'+cross(rules,c=case)
add(details('Stress su costi, ritardo e stop',body))
body=tab(['90/10 vs Solo','CAGR migliore','MaxDD migliore','Entrambi','Mediana Δ CAGR','Mediana Δ MaxDD'],[[nm[m]]+[str(int(R.loc[(m,'Solo'),v]))+' / 128' for v in ['growth','protection','both']]+[diff(R.loc[(m,'Solo'),v]) for v in ['dc','dd']] for m in markets])
add(details('128 variazioni dei parametri per paniere','<p>Conti da gennaio 2022. Cambiano congiuntamente le soglie, la finestra e il moltiplicatore di volatilità, il limite del punteggio e le regole di rientro. Il 90/10 supera E14 per CAGR e subisce un calo massimo più profondo in tutte le configurazioni e in tutti i mercati. Qui il confronto è con il solo favorito. Le mediane sono in punti.</p>'+body+'<p class="hint">Le prove usano gli stessi mesi. La frequenza dei successi non è una probabilità di successo futuro.</p>'))
O=read('ripristini').query('reference=="E14"')
body=tab(['Paniere','Min Δ CAGR (pp)','Max Δ CAGR (pp)','Senza i tre migliori¹','CAGR Margine²','CAGR E14²'],[[nm[m],diff(O.loc[O.market==m,'remaining'].min()),diff(O.loc[O.market==m,'remaining'].max()),diff(B.loc[(m,'E14'),'trim3']),pct(Q.loc[(m,'Margine'),'cagr']),pct(Q.loc[(m,'E14'),'cagr'])] for m in markets])
add(details('Dipendenza dai mesi migliori e dalle ultime tre rose europee','<p>Le prime due colonne misurano il vantaggio su E14 in punti annui ripristinando una singola decisione E14 per volta e ricostruendo il conto. In Europa il risultato può cambiare segno.</p>'+body+'<p class="hint">¹ Somma delle differenze log mensili moltiplicata per 100, rimossi i tre maggiori contributi senza rifare il percorso. ² Periodo gennaio 2024 – luglio 2026, escludendo gli ultimi tre mesi in tutti i mercati.</p>'))
add('</section><section id="metodo">'+h('Come interpretare i test','Ricerca retrospettiva sullo storico D2 già esaminato. Dei primi 24 mesi, 23 entrano nella prima stima e uno è escluso per prudenza. Ogni previsione usa soltanto gli esiti maturati fino al piano di due mesi prima. Le tre aree hanno esposizioni sovrapposte. Le 102 decisioni corrispondono a soli 34 mesi distinti.'))
add('''<p><b>ET32.</b> Undici azioni su 174 punti di partenza, 1.914 simulazioni. Il terzo ETF è il primo candidato ORIG di una famiglia diversa dopo i due titolari. Il motore conserva riserva, tetti, stop, rientri, sospensioni e le revisioni intermedie di Trade Republic. Un esercizio più ampio, fino a dieci ETF, è documentato nella ricerca D01-K.</p>
<p><b>ET33.</b> Regressione Ridge comune ai tre panieri con 14 variabili, tra cui forza relativa, volatilità, correlazione, stabilità del primato e tenuta del secondo nei giorni deboli del primo. Il criterio somma la variazione attesa di rendimento logaritmico e metà del miglioramento previsto del minimo logaritmico. Per abbandonare E14 serve un punteggio migliore in almeno il 75% di 499 ricampionamenti della stima. Questi valori sono scelte di ricerca. Il filtro favorisce E14 quando l’evidenza è debole.</p>
<p><b>ET34.</b> Conti autonomi con storico dal 2020, capitale iniziale di 10.000 USD per gli USA e 10.000 EUR per Europa e TR. Quote frazionarie, liquidità infruttifera, costo di 15 punti base per lato e 1 unità monetaria per eseguito. Nessuna imposta. Rendimenti da apertura ad apertura. Per i grafici il punto di fine mese è la prima apertura successiva. Le simulazioni non certificano la disponibilità effettiva dei prezzi né l’ordine degli eventi intragiornalieri.</p>
<p><b>Limiti.</b> Tre rose europee ricostruite da agosto a ottobre 2026. Per un dato TR mancante al piano del 3 maggio 2023 è stato usato l’ultimo valore osservato nella distanza dal massimo. Le serie incomplete entrano solo dove il calcolo è possibile. Nei percorsi mensili si contano 108 valorizzazioni di posizioni con un prezzo precedente, ripetizioni incluse. Nessun ribilanciamento bloccato nei 1.914 percorsi. La composizione storica dei panieri e la negoziabilità presso il broker restano da certificare.</p>
<p><b>Esito.</b> La soglia di crescita di mezzo punto annuo in ogni mercato rispetto a E14 e il limite di un punto di peggioramento del massimo calo sono entrambi mancati. Le prove sulla liquidità, sui parametri e sulla memoria del monitoraggio sono diagnosi successive. Il confronto successivo dovrebbe fissare per tutti la stessa storia dei titoli e misurare su mesi nuovi il valore di trasferire il 10% dal favorito al compagno.</p>
<footer>Perseo · ricerca ET32–34 · 15 dicembre 2026. Nessun risultato è una previsione di rendimento. Nessun ordine reale. <a href="#inizio">Torna all’inizio</a></footer></section></main></body></html>''')
target=root.parent/'Perseo_ET32-34_Secondo_ETF.html'
target.write_text('\n'.join(out),encoding='utf-8')
print(target,target.stat().st_size)

