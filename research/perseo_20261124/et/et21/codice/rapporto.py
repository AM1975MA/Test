"""Rapporto HTML autosufficiente. Stampa A4 con Chromium e Playwright facoltativa."""
import pandas as pd,numpy as np,json
from pathlib import Path
M=['USA','EU','TR'];N={'USA':'USA','EU':'Europa','TR':'Trade Republic'}
def data(n):return pd.read_csv('risultati/'+n+'.csv',dtype={'h':str})
def fmt(x,d=2,pm=False):return format(x,('+' if pm else '')+'.'+str(d)+'f').replace('.',',').replace('-','−')
def pct(x):return fmt(x*100)+'%'
def diff(x):return fmt(x*100,2,True)
def num(x):return format(int(x),',').replace(',','.')
def bs(x):return fmt(x*1000,2,True)
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def page(k,cat,title,desc,content):
    return f'<section id="p{k}"><header><b>PERSEO &nbsp; / &nbsp; ET21</b><span>{cat.upper()}</span></header><h1>{title}</h1><p class="lead">{desc}</p>{content}<footer><span>RICERCA ETF &nbsp; · &nbsp; 14 DIC 2026</span><b>0{k} &nbsp; / &nbsp; 06</b></footer></section>'
def note(a,b):return '<aside><strong>'+a+'</strong> '+b+'</aside>'
def h(a):return '<h2>'+a+'</h2>'
def p(a):return '<p>'+a+'</p>'
t=data('trasferimento');r=data('metriche');q=data('regressione');s=data('casualita');l=data('scala')
b=data('bande').query('scope=="ORIG" and method=="alberi" and calendar=="ordinato" and block==6')
u=data('coppia');o=data('coerenza');y=data('annuale').query('scope=="ORIG" and h=="M" and method=="alberi"')
def tr(m,a,kind='media',sample='esteso',period='Tutte'):
    return t.query('market==@m and metric==@a and sample==@sample and kind==@kind and period==@period').iloc[0]
def met(m,k,me='alberi',hor='M',scope='ORIG',sample='Comuni'):
    return r.query('market==@m and method==@me and h==@hor and scope==@scope and sample==@sample and model==@k').iloc[0]
def band(m,c,hor='M'):return b.query('market==@m and h==@hor and contrast==@c').iloc[0]
def rs(m):return s.query('model=="R1" and seed>0 and market==@m')
def cp(m,k):return u.query('market==@m and name==@k').iloc[0]
def count(z):return str(z.correct)+' / '+str(z.n)
def plain(m,k):return l.query('market==@m and h=="M" and model==@k')
pages=[]
body='<div class="figures"><div><b>43</b>mesi comuni</div><div><b>1.290</b>previsioni mensili¹</div><div><b>53.773</b>esiti fuori rosa</div></div>'
body+=h('Quale residuo entra nel modello')
body+=p('Q2 contiene già lo scarto rispetto al mercato. Qui R parte dallo scarto fra il rendimento giornaliero e la media esponenziale. ET20 lo normalizza, ne usa il quadrato con segno e rimuove la componente lineare dei segni. Si calcola alla vigilia, prima di conoscere il rendimento da prevedere.')
body+=h('Quante volte ExtraTrees prevede il segno giusto?')
body+=table(['Paniere','Base Q2','Solo R1','R e fase','Sempre su'],[[N[m],*[pct(met(m,k).accuracy) for k in ['Q','R1','Tutto']],pct(met(m,'Q').up)] for m in M])
body+=p('Con il seme originale, l’ultimo residuo normalizzato (R1) aggiunge 3 risposte corrette negli USA, 10 in Europa e 13 su Trade Republic. Prevedere sempre un rialzo dà rispettivamente 233, 239 e 227 risposte corrette su 430. Il margine di R1 rispetto a questa regola è di −14, +1 e +2.')
body+=h('Che cosa regge alle ripetizioni')
body+=p('Cambiando 12 volte la casualità degli alberi, il vantaggio medio di R1 sull’accuratezza scende a −0,47 punti negli USA, −0,17 in Europa e +0,83 su Trade Republic. Su quest’ultimo paniere il residuo rimescolato dà un risultato medio quasi identico.')
body+=note('Decisione per Perseo.','Tenere Q2 come riferimento di previsione e UNICA come strategia ufficiale. Nessuna delle estensioni soddisfa i criteri. Mantenere separata l’osservazione della coppia ET20. E14 rimane in ricerca e V01 fermo.')
body+='<p class="small">¹ Dieci ETF per ognuno dei 43 mesi comuni e per mercato, da gennaio 2022 a settembre 2026 con lacune. Il conteggio è per variante. Gli ETF dello stesso mese e i mercati possono essere correlati. Archivio D2 disponibile fino all’apertura del 2 novembre 2026.</p>'
pages.append(page(1,'Esito dello studio','Quanto aiuta la stabilità della fase a prevedere il mese?','Il filtro riduce i cambi di segno del segnale. Riaddestrando i modelli con residuo e fase, l’errore delle probabilità mensili aumenta in tutti e tre i panieri.',body))
body=h('Come misurare la regolarità')
body+=p('A ogni vigilia osservo la fase relativa tra il moto del prezzo e il residuo. Calcolo sette spostamenti di tre sedute nell’arco di 21. Li rappresento come vettori unitari per evitare falsi salti da +179° a −179°. La lunghezza della loro media ponderata misura la stabilità, da 0 a 1. Anche una fase quasi ferma può avere stabilità alta.')
body+=h('Errore assoluto sullo spostamento delle prossime tre sedute')
body+=table(['Paniere','Ultimo passo','Passo attenuato','Fase ferma'],[[N[m],*[fmt(x,2)+'°' for x in [tr(m,'atten-copy').base,tr(m,'atten-copy').new,tr(m,'atten-still').base]]] for m in M])
body+=p('Il passo medio, attenuato in base alla stabilità, riduce l’errore di circa 5–6° rispetto a ripetere l’ultimo movimento. Prevedere che la fase resti ferma dà un errore molto simile. Gli intervalli al 95% della differenza rispetto alla fase ferma comprendono tutti zero.')
body+=h('Quanto si muove la fase quando sembra regolare?')
body+=table(['Paniere','Poco stabile','Molto stabile','Scarto in gradi'],[[N[m],fmt(z.base)+'°',fmt(z.new)+'°',fmt(z['diff'],2,True)+'°'] for m in M for z in [tr(m,'still','stability1')]])
body+=p('Confronto fra metà alta e bassa per stabilità nello stesso mese, entro gruppi simili per verso del trend, qualità armonica e ampiezza dell’ultimo passo. Anche dopo questo controllo, la fase più stabile tende a muoversi meno nei successivi tre giorni di borsa.')
body+=note('Perché conta.','Una parte della regolarità riflette spostamenti piccoli. Estrapolare il verso della rotazione non offre un vantaggio sistematico sulla previsione di fase ferma. Le finestre armoniche consecutive condividono 60 delle 63 osservazioni.')
pages.append(page(2,'Dinamica della fase','Una fase regolare può quasi fermarsi','Ho separato la dimensione dello spostamento, la sua direzione e la dispersione dei passi. Il controllo si estende agli ETF esterni alla rosa mensile.',body))
def chart():
    z=['<svg role="img" aria-label="Frequenza dei cambi di segno su due letture distanti tre sedute" viewBox="0 0 640 164"><g font-size="13" fill="#163544">']
    for i,m in enumerate(M):
        a=tr(m,'fflip-flip');yy=32+48*i
        z.append(f'<text x="0" y="{yy+2}" font-weight="600">{N[m]}</text>')
        for j,(v,color) in enumerate([(a.base,'#718598'),(a.new,'#04786c')]):
            w=v*850;y0=yy-16+18*j
            z.append(f'<rect x="139" y="{y0}" width="{w}" height="12" rx="3" fill="{color}"/><text x="{147+w}" y="{y0+11}">{pct(v)}</text>')
    return ''.join(z)+'</g></svg>'
body=h('Cambi di segno a distanza di tre sedute')
body+='<div class="legend"><i></i>D originale &nbsp; &nbsp;<i class="teal"></i>D filtrato</div>'+chart()
body+=p('D confronta la fase osservata con otto scenari di segno delle ultime tre sedute. Il filtro fisso combina le ultime tre letture di D, a distanza di tre sedute, con pesi 3, 2 e 1 moltiplicati per la qualità armonica. Il filtro adattivo pondera anche per la stabilità disponibile a ciascuna lettura.')
body+=h('Accuratezza del segno mensile fuori dai primi dieci')
body+=table(['Paniere','ETF-mese','D','Fisso','Adattivo','Δ e intervallo 95%¹'],[[N[m],num(z.n),pct(z.base),pct(tr(m,'fhit-hit').new),pct(z.new),diff(z['diff'])+' ['+diff(z.l95)+' / '+diff(z.u95)+']'] for m in M for z in [tr(m,'ahit-hit')]])
body+='<p class="small">¹ Differenza adattivo meno D in punti percentuali, intervalli puntuali. Ogni mese pesa uguale. Prima apertura del mese fino alla successiva. Le frequenze dei cambi di segno sopra usano anche le righe con esito mancante.</p>'
body+=h('Quanto aggiunge il peso di stabilità al filtro fisso?')
body+=p('Il contributo è di +0,05 punti negli USA, −0,26 in Europa e +0,04 su TR. La maggior parte dello smussamento deriva dalla media di più letture. Fuori rosa la previsione sempre positiva indovina il 60,60%, 59,23% e 60,03% dei casi, più di ciascuna variante di D.')
body+=note('Sui dieci originali.','Il filtro adattivo cambia l’accuratezza rispetto a D di +3,49, +2,35 e −2,17 punti. Anche qui i tre intervalli comprendono zero. Il segno del confronto cambia fra i mercati.')
pages.append(page(3,'Segnale e rumore','Meno cambi di segno, pochi errori evitati','Sul pannello esteso il filtro fisso porta la frequenza dei cambi di segno da circa 47–48% a 27–28%. La direzione futura del prezzo resta incerta.',body))
body=h('Riduzione del Brier mensile rispetto alla base, in millesimi')
body+=table(['Paniere','R1','Blocco R','R e fase','Intervallo 95% R e fase'],[[N[m],*[bs(band(m,k).delta) for k in ['R1-Q','R-Q','Tutto-Q']],bs(z.l95)+' / '+bs(z.u95)] for m in M for z in [band(m,'Tutto-Q')]])
body+=p('Il Brier misura l’errore quadratico medio delle probabilità di rialzo. Uno scarto positivo in tabella indica un miglioramento. In Europa il limite superiore del modello completo è poco sotto zero. Il peggioramento resta visibile con blocchi di 3 e 12 mesi e conservando i buchi di calendario.')
body+=h('Perché i 26 segni corretti in più non bastano')
body+=table(['Paniere','Δ segni, 12 semi¹','Δ Brier medio²','Δ Brier vs rimescolato²'],[[N[m],diff(v.gain.mean())+' pp',bs(v['diff'].mean()),bs(v.diff_placebo.mean())] for m in M for v in [rs(m)]])
body+='<p class="small">¹ Differenza media di accuratezza fra R1 e Q2. ² Millesimi di Brier risparmiati. Il confronto rimescola R1 tra gli ETF disponibili nello stesso mese e mercato. Si tratta di 12 ripetizioni sugli stessi dati.</p>'
body+=p('Una previsione che passa da 49,9% a 50,1% cambia il segno assegnato. Una stima molto sicura nella direzione sbagliata pesa di più sul Brier. L’accuratezza con soglia al 50% e la qualità delle probabilità possono quindi dare indicazioni diverse.')
body+=h('Controlli sul residuo e sulla fase')
body+=p('Inserendo R di ET20 in valore diretto, senza normalizzazione per volatilità e senza indicatore di lacuna, la riduzione media del Brier in tre semi è −0,02, −1,84 e −2,35 millesimi. Usare il modello completo solo sulla metà più stabile della rosa peggiora il Brier mensile nei tre mercati.')
body+=note('Confronto a 21 sedute.','Aggiungere la dinamica alla fase istantanea migliora il Brier di 0,54, 1,75 e 1,89 millesimi nel primo addestramento. Con il seme 37 il segno si inverte nei tre mercati. Sul mese il primo addestramento peggiora in tutti e tre.')
pages.append(page(4,'Riaddestramento','Il residuo cambia le previsioni','R1 usa il residuo alla vigilia normalizzato per la varianza a 63 sedute. Il blocco R aggiunge medie, intensità e direzione. La versione completa include anche il movimento della fase.',body))
def yr(v,m):
    x=y[(y.year==v)&(y.market==m)&(y.model=='Tutto')].iloc[0]
    return bs(x['diff'])
body=h('Modello completo contro Q2 per anno, sul mese')
body+=table(['Anno','Mesi comuni','USA','Europa','Trade Republic'],[[v,int(y[y.year==v].months.iloc[0]),*[yr(v,m) for m in M]] for v in sorted(y.year.unique())])
body+=p('Millesimi di Brier risparmiati. Nel 2023 il modello completo migliora nei tre mercati su appena sei mesi comuni. Nel 2022 e nel 2024 peggiora ovunque. Il 2026 si ferma a settembre per il confronto comune.')
body+=h('Gli altri modelli confermano il vantaggio?')
body+=table(['Paniere','Logistica¹','Errore Q2²','Errore R e fase²','Δ rango Ridge³'],[[N[m],bs(met(m,'Tutto','logistica')['diff']),pct(v.query('method=="alberi" and model=="Q"').RMSE.iloc[0]),pct(v.query('method=="alberi" and model=="Tutto"').RMSE.iloc[0]),fmt(v.query('method=="ridge" and model=="Tutto"').d_ic.iloc[0],4,True)] for m in M for v in [q.query('market==@m and h=="M" and sample=="Comuni"')]])
body+='<p class="small">¹ Riduzione del Brier in millesimi, modello completo contro logistica di base. ² Radice dell’errore quadratico medio di ExtraTrees sul rendimento individuale. ³ Variazione della correlazione di Spearman tra ordine previsto e realizzato, media mensile. Per Ridge il riferimento è Q3 esteso all’orizzonte mensile.</p>'
body+=p('La regressione logistica assegna probabilità meno accurate nei tre panieri. L’errore nella stima dei rendimenti individuali aumenta ovunque per ExtraTrees. Il ranking Ridge migliora su TR e peggiora negli altri due mercati.')
body+=note('Sui due titolari, valutati singolarmente.','In 86 previsioni per mercato, il modello completo peggiora il Brier di 5,53 millesimi negli USA, 9,15 in Europa e 4,32 su TR. Il segno del rendimento medio dei due è una domanda diversa, esaminata nella pagina successiva.')
pages.append(page(5,'Anni e modelli','Il vantaggio del 2023 si perde nel 2024','Ho verificato separatamente l’ordine dei titoli, l’errore sul rendimento e la probabilità di rialzo.',body))
body=h('Segno della coppia equiponderata fra due piani')
body+=table(['Paniere','D corretto','Sempre su','Moto breve','D filtrato¹','Entrambi stabili²'],[[N[m],count(z),str(z.up)+' / '+str(z.n),str(z.short)+' / '+str(z.n),count(cp(m,'D_smussato')),count(cp(m,'entrambi_stabili'))] for m in M for z in [cp(m,'D')]])
body+='<p class="small">¹ I casi cambiano al cambiare del filtro. Il filtro adattivo dà gli stessi conteggi. ² D originale con entrambi i titolari almeno alla mediana della stabilità dei dieci. I denominatori sono le occasioni con segnale.</p>'
body+=p('D riconosce 2 dei 6 ribassi USA, 4 dei 6 europei e 4 dei 7 su TR, con 2, 1 e 0 falsi allarmi. Filtrando per stabilità restano appena 17 occasioni complessive e 13 segni corretti. Su TR i tre errori iniziali restano tutti fra i casi più stabili.')
body+=p('Anche coerenza, rotazione, energia e margine angolare danno risposte miste. Per esempio, la coerenza mediana fra i due ETF è 0,76 nei casi corretti e 0,35 negli errori USA. In Europa è 0,69 e 0,91, su TR 0,65 e 0,68. I pochi errori osservati rendono fragile qualsiasi soglia.')
body+=h('Come è stata verificata la previsione')
body+=p('Stime trimestrali crescenti dal 2020 con esiti già maturi prima del trimestre. Ogni stima usa almeno dodici mesi per mercato. ExtraTrees usa 64 alberi. Le probabilità derivano dalla frequenza ponderata dei rialzi nelle foglie. Il controllo replica 7.520 previsioni Q2 sui quattro orizzonti e 1.750 valori Ridge Q3 a cinque sedute.')
body+=p('30 confronti principali su mese e 21 sedute, intervalli simultanei al 95% con 12.000 ricampionamenti sincronizzati di blocchi di sei mesi. Le analisi dei filtri, le prove successive e le coppie sono esplorative. Dati rettificati e composizione storica non certificati alla data. Nessuna simulazione del conto, di costi o fiscalità.')
body+=note('Passo successivo.','Conservare D invariato e registrare anche le astensioni. Valutare una sola volta i 24 nuovi piani per mercato quando saranno maturi. I dati attuali sono storici. Nessuna automazione attiva.')
pages.append(page(6,'Coppia e verifiche','La coppia rimane in osservazione','Il test riproduce le 48 occasioni di ET20 in cui i due titolari avevano trend opposti e valori di D di segno opposto. Gli stessi dati avevano fatto emergere questa ipotesi.',body))
css="""
*{box-sizing:border-box} body{margin:0;background:#e8eeed;color:#153245;font:15px/1.49 'Inter',Arial,sans-serif;font-variant-numeric:tabular-nums}
section,article{max-width:800px;margin:18px auto;padding:44px 48px;background:white;border-radius:4px}header,footer,.legend{display:flex;align-items:center;justify-content:space-between;font-size:11px;letter-spacing:1.55px;color:#44606a}header{border-bottom:2px solid #163544;padding-bottom:11px}header b{color:#057569}footer{margin-top:24px;padding-top:12px;border-top:1px solid #b8c7c9;font-size:10px}
h1{font-size:33px;letter-spacing:-1.15px;line-height:1.13;margin:22px 0 12px;color:#103343}h2{font-size:18px;line-height:1.24;margin:23px 0 10px;letter-spacing:-.3px}.lead{font-size:17px;color:#405969;line-height:1.42;margin-bottom:19px}p{margin:10px 0 13px}aside{background:#e8f4f0;border-left:3px solid #04776b;padding:13px 15px;margin-top:18px;line-height:1.42}strong{color:#00675e}.small{font-size:12px;color:#526976}.figures{display:flex;gap:12px;margin:22px 0}.figures div{flex:1;background:#edf3f4;padding:14px 12px;font-size:12px}.figures b{display:block;color:#07695e;font-size:27px;line-height:1.25}
table{width:100%;border-collapse:collapse;font-size:13px;white-space:nowrap}th,td{text-align:right;padding:8px 7px;border-bottom:1px solid #d6e0e1}th{font-weight:600;background:#163949;color:#fff;font-size:12px}th:first-child,td:first-child{text-align:left}td:first-child{font-weight:600}tr:nth-child(even){background:#f1f5f6}.scroll{overflow:auto}svg{display:block;width:100%;max-height:174px}.legend{justify-content:flex-start;letter-spacing:0;font-size:12px}.legend i{background:#718598;width:12px;height:10px;margin-right:6px}.legend i.teal{background:#04786c}
nav{display:flex;gap:15px;padding:13px;justify-content:center;flex-wrap:wrap;background:#133545}a{color:#f5fcfc;font-weight:600;text-decoration:none;font-size:13px}select{font:inherit;margin:4px 8px 12px 0;border:1px solid #94b5b2;background:white;border-radius:6px;padding:6px 9px;color:#103343}label{display:inline-block;font-size:13px}article h2{margin-top:0}
@media(max-width:650px){section,article{padding:22px 16px;margin:8px auto}h1{font-size:28px}.lead{font-size:16px}.figures{gap:4px}.figures b{font-size:21px}.figures div{padding:10px 6px;font-size:11px}header{font-size:10px;letter-spacing:.7px}footer{font-size:9px;letter-spacing:1px}.scroll{margin-right:-8px}table{font-size:12.5px}}
@page{size:A4;margin:0}
@media print{body{background:white;print-color-adjust:exact;-webkit-print-color-adjust:exact;font-size:10.4pt;line-height:1.41}section{margin:0;width:210mm;height:296.8mm;max-width:none;position:relative;padding:14mm 15mm 16mm;break-after:page}section:last-of-type{break-after:auto}nav,article{display:none}footer{position:absolute;bottom:11mm;left:15mm;right:15mm}h1{font-size:24pt;margin:17px 0 12px}h2{margin:18px 0 9px;font-size:13.6pt}.lead{font-size:12pt}.small{font-size:9pt}aside{margin-top:15px}th{font-size:8.6pt}td{font-size:9.6pt}.scroll{overflow:visible}}
"""
controls="""<article id="analisi"><h2>Esplora i risultati del riaddestramento</h2>
<label>Orizzonte<br><select id="h"><option value="M">Piano successivo</option><option value="21">21 sedute</option><option value="10">10 sedute</option><option value="5">5 sedute</option></select></label>
<label>Modello<br><select id="method"><option value="alberi">ExtraTrees</option><option value="logistica">Logistica</option></select></label>
<label>Gruppo<br><select id="scope"><option value="ORIG">Dieci originali</option><option value="Titolari">Due titolari</option></select></label>
<label>Campione<br><select id="sample"><option value="Comuni">Mesi comuni</option><option value="Tutte">Tutti i mesi validi</option><option value="Separate">Origini separate</option><option value="Dal2023">Comuni dal 2023</option><option value="Senza_recuperi">Senza recuperi</option></select></label>
<div class="scroll"><table><thead><tr><th>Paniere</th><th>Versione</th><th>Casi</th><th>Accuratezza</th><th>Bilanciata</th><th>Brier</th><th>Δ × 1.000</th></tr></thead><tbody id="results"></tbody></table></div>
<p class="small">Il confronto è con la base del modello selezionato. Δ positivo indica minore errore. L’accuratezza bilanciata dà lo stesso peso alle due classi. La versione istantanea include il blocco R e l’ultimo spostamento. Le scelte qui sopra cambiano soltanto questa tabella.</p></article>"""
tab=r[r.model.isin(['Q','R1','R','Foto','Tutto'])][['market','h','method','scope','sample','model','n','accuracy','balanced','br','diff']]
script='<script>const rows='+tab.to_json(orient='records',double_precision=10)+""";
const lab={Q:'Base',R1:'R1',R:'Blocco R',Foto:'R e fase istantanea',Tutto:'R e fase completa'},ids=['h','method','scope','sample'];
const format=(v,k)=>v.toFixed(k).replace('.',',');
function redraw(){let t='';for(let m of ['USA','EU','TR'])for(let r of rows.filter(x=>x.market===m&&ids.every(i=>x[i]===document.getElementById(i).value))){let a=[m,lab[r.model],r.n,format(100*r.accuracy,2)+'%',format(100*r.balanced,2)+'%',format(r.br,5),format(r.diff*1000,2)];t+='<tr>'+a.map(z=>'<td>'+z+'</td>').join('')+'</tr>'}document.getElementById('results').innerHTML=t}
ids.forEach(i=>document.getElementById(i).onchange=redraw);redraw();</script>"""
file=Path('Perseo_ET21_Fase_e_residuo.html')
nav='<nav>'+''.join(f'<a href="#{i}">{n}</a>' for i,n in zip(['p1','analisi','p2','p3','p4','p5','p6'],['Esito','Esplora','Fase','Filtro','Residuo','Anni','Coppia']))+'</nav>'
file.write_text('<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET21 · Fase e residuo</title><style>'+css+'</style><body>'+nav+pages[0]+controls+''.join(pages[1:])+script+'</body></html>')
