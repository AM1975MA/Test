"""Generate the portable HTML and the complete 420-row summary."""
from pathlib import Path
from html import escape
import pandas as pd
import numpy as np
P=Path('et135')
def read(p):return pd.read_csv(P/p,float_precision='round_trip')
s=read('out/summary.csv')
assert len(s)==420 and not s.duplicated(['market','sample','model']).any()
s.sort_values(['market','sample','model']).rename(columns=dict(market='paniere',sample='campione',model='metodo',months='mesi_T2',t2='T2',up2='rialzi_2',down2='ribassi_2',n10='mesi_NDCG10',ndcg10='NDCG_10',up10='rialzi_10',down10='ribassi_10',full10='mesi_conteggi_10')).to_csv(P/'Perseo_ET135_risultati.csv',index=False,decimal=',',float_format='%.9f',sep=';',encoding='utf-8-sig')
v=s.set_index(['market','sample','model'])
b=read('out/bands.csv').query('block==6').set_index(['market','metric','contrast'])
p=read('b/summary.csv').set_index(['market','contrast'])
a=read('out/access.csv').set_index(['market','model'])
dep=read('out/depth.csv').set_index('market')
mo=read('out/moves.csv').set_index(['market','model','depth'])
mk=['USA','EU','TR']
def get(m,k,ss='main'):return v.loc[m,ss,k]
def n(x,sign=False):return format(x,'+.4f' if sign else '.4f').replace('.',',').replace('-','−')
def d(x):return n(x,True)
def num(x):return format(x,'g').replace('.',',')
def change(m,k,x):return str(int(get(m,'R')[x]))+' → '+str(int(get(m,k)[x]))
def tab(head,body):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in head)+'</tr></thead><tbody>'+''.join('<tr'+(' class="pick"' if row[0]=='D' else '')+'>'+''.join('<td>'+escape(str(j))+'</td>' for j in row)+'</tr>' for row in body)+'</tbody></table></div>'
def interval(t):
    return '['+d(t.lo)+', '+d(t.hi)+']' if not t.constant else 'Identico'
out=['''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET135 · Quanti ETF considerare?</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f4f3;color:#193241;font:16px/1.53 system-ui,sans-serif}main{max-width:980px;margin:auto;padding:24px 18px 54px}header{background:#123145;border-radius:16px;color:#fff;padding:clamp(22px,5vw,46px)}h1{font-size:clamp(30px,5.1vw,48px);letter-spacing:-.04em;line-height:1.04;margin:18px 0}header p{font-size:18px;max-width:700px}small{font-size:12px;letter-spacing:.1em;color:#a8e8d9;font-weight:700}h2{font-size:24px;line-height:1.21;letter-spacing:-.02em;margin:36px 0 12px}h3{margin:4px 0}p{max-width:83ch}section,details,figure{padding:16px;margin:12px 0;border-radius:12px;background:white;border:1px solid #d5dfe0}.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-variant-numeric:tabular-nums;font-size:14px}th,td{text-align:right;border-bottom:1px solid #dfe5e6;padding:9px 10px}th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:white;font-weight:650}th,th:first-child,.pick td{background:#dfefeb;color:#0b594f}tr:last-child td{border-bottom:0}summary{cursor:pointer;font-weight:bold}aside{background:#fff1d9;padding:16px 21px;border-left:4px solid #c4832c;margin:18px 0}figcaption,.note{font-size:14px;color:#446273}svg{display:block;width:100%;height:auto}a{color:#10665a}label{cursor:pointer;display:inline-block;font-weight:700;margin:3px;padding:8px 13px;border:1px solid #96b5bb;border-radius:7px}input{position:absolute;opacity:0}input:checked+label{background:#153d4c;color:white}input:focus-visible+label{outline:3px solid orange}.panel{display:none}#s0:checked~.p0,#s1:checked~.p1,#s2:checked~.p2{display:block}@media print{body{background:white}main{padding:0}header{background:white;padding:0;color:#163240}small{color:#1a6152}label,input{display:none}.panel{display:block}details>*{display:block}section,table,figure{break-inside:avoid}td,th{font-size:11px;padding:5px}}
</style><main><header><small>PERSEO &nbsp; / &nbsp; L07 &nbsp; / &nbsp; 18 DICEMBRE 2026</small><h1>Quanti ETF conviene considerare?</h1><p>La profondità dinamica migliora di poco la classifica negli USA, resta quasi neutra in Europa e peggiora su Trade Republic. R rimane il riferimento di ricerca per i primi dieci.</p><small>ET135 E ET135B &nbsp; · &nbsp; 14 GRADUATORIE &nbsp; · &nbsp; 14 ALTRI LAYER CONGELATI</small></header>
<h2>1 &nbsp; Il test principale</h2>
<p>R considera i primi 20 ETF per probabilità di rialzo forte stimata da ET90. D determina il numero K a ogni data. Se il segnale si concentra su pochi ETF, K si riduce. Quando è diffuso, K aumenta. Entrambi ordinano gli ETF ammessi per prodotto crescente dei ranghi ET90 e ORIG.</p>''']
out.append(tab(['Paniere','K mediano','K min–max','Mesi NDCG','R','D','Δ D − R'],[[m,num(k.kmedian),f'{int(k.kmin)}–{int(k.kmax)}',int(t.n10),n(get(m,'R').ndcg10),n(t.ndcg10),d(t.ndcg10-get(m,'R').ndcg10)] for m in mk for k,t in [(dep.loc[m],get(m,'D'))]]))
out.append('''<p class="note">Dal 2024. K riassume i 33, 34 e 28 mesi principali. La NDCG@10, da 0 a 1, premia una posizione più alta dei rialzi forti. Si escludono un mese USA e quattro EU senza vincitori forti. L'ideale è 1.</p>
<figure><svg viewBox="0 0 720 232" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Differenza D meno R sulla NDCG nei primi dieci, con bande simultanee. Tutte le bande attraversano zero."><g font-family="system-ui" font-size="16" fill="#143a49"><text x="12" y="21" font-weight="700">NDCG@10 · differenza e banda simultanea al 95%</text>''')
def x(t):return 363+2710*t
for tick in [-.10,-.05,0,.05,.10]:
    xx=x(tick)
    out.append(f'<path d="M {xx} 35 V 194" stroke="{("#395967" if not tick else "#d2dee1")}" stroke-dasharray="4 3"/><text x="{xx}" y="218" text-anchor="middle">{str(tick).replace(".",",")}</text>')
for i,m in enumerate(mk):
    t=b.loc[m,'ndcg10','D-R'];y=61+53*i
    out.append(f'<text x="12" y="{y+6}" font-weight="700">{m}</text><path d="M{x(t.lo)} {y} H{x(t.hi)}" stroke="#1b8275" stroke-width="5" stroke-linecap="round"/><circle cx="{x(t.delta)}" cy="{y}" r="7" fill="#153448" stroke="white" stroke-width="1.5"/><text x="715" y="{y+6}" text-anchor="end">{d(t.delta)}</text>')
out.append('''</g></svg><figcaption>Il punto è lo scarto medio. La linea indica la banda con blocchi di sei mesi. In tutti i panieri la banda comprende zero. In Europa lo scarto è vicino a zero e la banda è molto stretta.</figcaption></figure>''')
out.append(tab(['Paniere','Banda a 6 mesi','Senza i 3 mesi migliori','D − intero paniere X'],[[m,interval(t),d(t.omit3),d(b.loc[m,'ndcg10','D-X'].delta)] for m in mk for t in [b.loc[m,'ndcg10','D-R']]]))
out.append('''<aside><b>D non supera il criterio registrato.</b> In ciascun paniere serviva almeno +0,01 su R. Negli USA il vantaggio diventa negativo togliendo i tre mesi più favorevoli. Nessun vantaggio robusto emerge rispetto a X, che applica il prodotto dei ranghi a tutti gli ETF idonei.</aside>
<h2>2 &nbsp; Dove cambia la graduatoria</h2><p>In ogni mese principale, la parte di NDCG@10 attribuita ai primi due posti rimane identica tra R e D. Tutto lo scarto nasce dai posti 3–10. Il saldo T2 dei primi due considera anche i ribassi, quindi può cambiare.</p>''')
out.append(tab(['Paniere','Mesi T2','Mesi con cambi nei 2','Rialzi R → D','Ribassi R → D','Δ T2'],[[m,int(t.months),int(mo.loc[m,'D',2].changed),change(m,'D','up2'),change(m,'D','down2'),d(t.t2-get(m,'R').t2)] for m in mk for t in [get(m,'D')]]))
out.append('''<p>Su Trade Republic (TR) D cambia i primi due in cinque mesi. A marzo 2025 e luglio 2026 un ETF con ribasso forte lascia il posto a uno con esito intermedio. Questi due cambi spiegano tutto il guadagno T2. Sui 33 mesi con i primi due osservabili il vantaggio di D scende a +0,0234.</p>
<h3>Le 42 esclusioni di Trade Republic</h3><p>Nei 28 mesi principali, 42 dei 56 posti di testa di ORIG appartengono a ETF fuori dai primi venti ET90. Seguiamo queste 42 occorrenze attraverso i diversi metodi.</p>''')
out.append(tab(['Regola','Ammesse','Nei 10','Nei 2','Rialzi nei 2','Ribassi nei 2'],[[label]+[int(t[f]) for f in ('allowed','hit10','hit2','up2','down2')] for k,label in [('R','R · venti'),('D','D · dinamica'),('G','G · recupero'),('DGF','DGF · combinazione'),('DI','DI · ordine ORIG nei dieci di D')] for t in [a.loc['TR',k]]]))
out.append('''<p>Il riordino D ammette 23 delle 42 occorrenze. Sei arrivano nei primi due, con due rialzi e un ribasso. Estendendo l’osservazione ai dieci ETF, D fa entrare 73 occorrenze rispetto a R, di cui 20 rialzi e 15 ribassi. Escono 25 rialzi e 18 ribassi. Il bilancio è di cinque vincitori e tre perdenti in meno.</p>
<h2>3 &nbsp; Le tre modifiche considerate separatamente</h2>
<p>Ogni valore è la media delle quattro differenze ottenute attivando una sola modifica e lasciando invariate le altre due. Le unità sono punti di NDCG@10.</p>''')
out.append(tab(['Paniere','D · profondità','G · recupero','F · somma dei reciproci'],[[m]+[d(b.loc[m,'ndcg10','avg'+j].delta) for j in 'DGF'] for m in mk]))
out.append('''<p>Nessuna delle tre modifiche migliora la NDCG@10 in tutti i panieri. In TR le bande di D e DI rispetto a ORIG sono positive alle tre lunghezze considerate. Confrontando D con R il vantaggio scompare.</p>
<h2>4 &nbsp; Confronto delle 14 graduatorie</h2><p>Seleziona il paniere per confrontare la classifica e gli esiti nei primi due posti. Il confronto principale è evidenziato sulla riga D.</p>
<div class="tabs">''')
for i,name in enumerate(('USA','Europa','Trade Republic')):
    out.append(f'<input type="radio" name="basket" id="s{i}"'+(' checked' if i==0 else '')+f'><label for="s{i}">{name}</label>')
for i,m in enumerate(mk):
    out.append(f'<section class="panel p{i}"><h3>{m} · {int(get(m,"R").months)} mesi per T2</h3>')
    out.append(tab(['Metodo','NDCG@10','T2','Rialzi nei 2','Ribassi nei 2','T2 esteso'],[[k,n(t.ndcg10),n(t.t2),int(t.up2),int(t.down2),n(get(m,k,'two').t2)] for k in ['L07','ET90','ORIG','R','I','D','G','F','DG','DF','GF','DGF','DI','X'] for t in [get(m,k)]]))
    out.append('</section>')
out.append('''</div><p class="note">L07 è la scelta trimestrale congelata. ET90 ordina per probabilità di rialzo forte. ORIG è la graduatoria iniziale. I applica ORIG ai dieci di R e DI ai dieci di D. G aggiunge i primi due ORIG all'insieme dei candidati senza garantirne la posizione. F sostituisce il prodotto con la somma dei reciproci dei ranghi aumentati di uno. Le lettere unite combinano le modifiche.</p>
<h2>5 &nbsp; I cinque mesi esclusi cambiano il risultato?</h2>
<p>ET135B verifica la sensibilità dopo la lettura del test principale. In TR cinque mesi completi avevano almeno un esito mancante nei dieci di una graduatoria. In ognuno c’erano già almeno dieci rialzi noti. A mediana P01 fissa si può calcolare ogni estremo possibile della differenza, assegnando a ogni ETF lo stesso esito nei metodi confrontati.</p>''')
out.append(tab(['TR · NDCG@10','28 mesi','Minimo su 33','Massimo su 33'],[[k,d(t.delta),d(t.low),d(t.high)] for k in ('D-R','D-X','DI-I','G-R','F-R') for t in [p.loc['TR',k]]]))
out.append('''<aside><b>Il segno della differenza D − R resta negativo anche nel caso più favorevole.</b> È determinato esattamente in 31 mesi su 33. Rimangono incerti luglio 2024 e giugno 2025. Questi limiti descrivono i dati mancanti a etichette fisse. L’incertezza statistica sulle date future rimane.</aside>
<h3>Quali nomi entrano e in che ordine</h3><p>Per isolare la composizione si considera il punteggio medio su tutti gli ordini possibili dei dieci ETF. La differenza fra punteggio reale e media misura il contributo dell’ordine. Le due componenti sommate ricostruiscono lo scarto osservato, salvo arrotondamenti.</p>''')
out.append(tab(['D − R','Composizione','Ordine','Totale'],[[m,d(t.membership),d(t.order),d(t.delta)] for m in mk for t in [p.loc[m,'D-R']]]))
out.append('''<h2>6 &nbsp; Metodo e controlli</h2><details open><summary>Come leggere i risultati</summary><p>Si usano i primi piani mensili da gennaio 2022 a ottobre 2026 per un totale di 174 piani. Il campione principale parte da gennaio 2024. Rendimento tra apertura e apertura in USD per USA, in EUR per EU e TR. Un rappresentante P01 idoneo per famiglia. Rialzo e ribasso forti ad almeno 5 punti percentuali sopra o sotto la mediana dei rendimenti validi del paniere.</p><p>T2 è la media ponderata delle etichette +1, 0 e −1 dei primi due posti. Il primo pesa il 61,3%, il secondo il 38,7%. La NDCG@10 usa i soli rialzi forti, scontati per posizione e normalizzati rispetto al miglior ordine del mese. I conteggi sommano occorrenze mensili. Gli stessi ETF possono ricorrere più volte.</p><p>K usa l’eccesso positivo x della probabilità ET90 sulla media di ciascun piano. Si arrotonda per eccesso (Σx)² / Σ(x²), con minimo 10. Se il punteggio è uniforme si considerano tutti gli idonei. Nessun parametro è stato scelto dopo gli esiti. Due e dieci misurano il ranking. Il numero di titolari resta invariato.</p></details>
<details><summary>Incertezza, date e legenda del CSV</summary><p>Confronto simultaneo di 114 differenze tra metodi ed effetti marginali sui tre mercati e sulle due metriche. Sono state effettuate 12.000 estrazioni sincronizzate per blocchi di 3, 6 e 12 mesi. Nessuna banda D − R esclude zero. Le differenze costanti sono identificate a parte. Storico già usato, disponibilità originaria dei cataloghi e rettifiche dei prezzi da certificare. Nessuna decisione operativa.</p>
<p>Nel CSV, main indica il campione principale, two le date con i primi due osservati in tutti i 14 metodi, dev il 2022–23 e whole l’intero periodo a liste complete. known esclude dalla misura le date con chiusura locale successiva alla data di conoscenza di UNICA. common usa date con dieci esiti osservati comuni ai panieri e common_info richiede anche mesi informativi in tutti e tre. Gli anni usano i rispettivi mesi principali. I conteggi a dieci posti usano sempre mesi a liste complete. T2 esteso TR include 33 mesi, uno in più di ET134 perché cambiano i metodi a confronto.</p></details>
<p class="note">Perseo · Ricerca interna L07 · <a href="https://github.com/AM1975MA/Test/commit/5ed80fdaef3934b8ea0af49486c62c30e65c0681">Protocollo</a> · <a href="https://github.com/AM1975MA/Test/commit/539b3dc221e5878fea54d9cb131fdc17f6539ddd">ET135</a> · <a href="https://github.com/AM1975MA/Test/commit/91eddd847ad444d8f74d8cc4c12fe285fc62796b">ET135B</a></p></main></html>''')
(P/'Perseo_ET135.html').write_text(''.join(out),encoding='utf8')
