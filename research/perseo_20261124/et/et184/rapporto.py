"""Rapporto autonomo per l'analisi dei conti e dei componenti."""
from comune import *
import html
def read(n):
 f=O/(n+'.csv')
 return pd.read_csv(f if f.exists() else str(f)+'.gz')
def pct(x):
 return f'{100*x:.2f}%'.replace('.',',')
def pp(x):
 return f'{x*100:+.2f}'.replace('.',',').replace('-','−')
def fmt(x):
 return f'{x:.3f}'.replace('.',',')
def tab(cols,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in cols.split('|'))+'</tr></thead><tbody>'+''.join('<tr class="'+c+'">'+''.join('<td>'+str(v)+'</td>' for v in r)+'</tr>' for c,r in rows)+'</tbody></table></div>'
raw=read('ricomposizione');data=raw.set_index(['area','fase','modello'])
def get(k,a='TR',g='verifica'):return data.loc[(a,g,k),:]
def char(k):
 return 'good' if k in ['R3','R2'] else 'warn' if k=='S11' else 'light' if k=='UNICA' else ''
final=['UNICA','E14','S00','S10','S11','R0','R1','R2senzaC','R2','R3','R4']
title={'S11':'S11 · E0344 + F7 + C','S00':'S00 · E0344','S10':'S10 · E0344 + F7','R1':'R1 · pesi E14 + C','R0':'R0 · pesi E14','R2senzaC':'R2 senza C','R2':'R2 · pesi F7 + C','R3':'R3 · due quote uguali','R4':'R4 · concordanza forte'}
rows=[]
for k in final:
 v=get(k)
 rows.append((char(k),[title.get(k,k),'<b>'+pct(v.med)+'</b>',pct(v.p10),pct(v.dd90),f'{v.vince}/90' if k!='UNICA' else '—',f'{v.entro1}/90' if k!='UNICA' else '—',pct(v.joint)]))
main=tab('Modello|CAGR mediano|CAGR P10|Perdita P90|Vince|Rischio|Stress',rows)
cross=tab('Modello|USA · 90|EU · 90|TR · 90|Insieme · 270|TR · 300|Catalogo TR',[(char(k),[k,*[pct(get(k,a).med) for a in M+['TUTTI']],pct(get(k,'TR','tutti').med),pct(get(k,'TR','catalogo').med)]) for k in ['UNICA','E14','A00','S00','S10','S11','R2','R3']])
frozen=[('UNICA','Riferimento'),('S10','CAGR intero sui 630'),('V','Finestre sui 630'),('E0244_00000','Finestre su USA ed EU'),('E0344_10000','Finestre su TR'),('F7','Finestre e limite P90')]
fix=tab('Selezione|Regola|CAGR 270|CAGR TR|P90 TR|Finestre TR vinte',[(char(k),[lab,k,pct(get(k,'TUTTI').med),pct(get(k).med),pct(get(k).dd90),str(int(get(k).vince12))+'/47' if k!='UNICA' else '—']) for k,lab in frozen])
wf=read('annuali');yr=[]
for y in [2024,2025,2026]:
 u=wf[(wf.area=='TR')&(wf.anno==y)].set_index('origine')
 yr.append(('',[str(y)+(' · 10 mesi' if y==2026 else ''),pct(u.iloc[0].medUnica),*[pct(u.at[g,'medRend'])+'<small>'+u.at[g,'modello']+'</small>' for g in ['TUTTI','ESTERI','TR']]]))
annual=tab('Tratto TR|UNICA|Scelta da 630|Scelta da 420 USA/EU|Scelta da 210 TR',yr)
B=read('coppie');E=read('test_ricomposizione')
tests=pd.concat([B,E]).query("blocco==6 and area=='TR'").drop_duplicates('contrasto').set_index('contrasto')
signif=tab('Scarto su TR|Punti|Intervallo semplice 95%|Simultaneo 95%',[(char(k.split()[0]),[k,pp(t.delta),pp(t.lo)+' / '+pp(t.hi),pp(t.simultLo)+' / '+pp(t.simultHi)]) for k in ['S11 vs UNICA','S11 vs S10','S11 vs A11','R2 vs UNICA','R3 vs UNICA','R2 vs R2senzaC'] for t in [tests.loc[k]]])
F=read('robustezza').set_index(['area','fattore'])
fact=[]
for k,lab in [('C','Concordanza C'),('F7','Scambio finale F7'),('cluster','Vincolo di cluster nel ripiego'),('tetto','Tetto di crisi'),('shock','Protezione shock'),('E0244','E0244 contro pesi E14'),('E0344','E0344 contro pesi E14'),('E0444','E0444 contro pesi E14'),('E0414','E0414 contro pesi E14')]:
 t=F.loc[('TR',k)]
 fact.append(('good' if k=='C' else '',[lab,str(int(t.positivo))+'/'+str(int(t.n)),pp(t.med),pp(t.medDD),pp(t.medStress),pp(F.at[('USA',k),'med']),pp(F.at[('EU',k),'med'])]))
fac=tab('Attivazione|TR positivi|TR CAGR|TR P90|TR stress|USA CAGR|EU CAGR',fact)
layer=read('layer_verifica').query("gruppo!='MAIN'").set_index(['area','contrasto'])
interpret=[
 ('STRICT','Idoneità','Il filtro più severo alza la perdita P90 su TR. Conservare il controllo dei dati disponibili.'),
 ('NO_EQ','Famiglie','Mantenere gli equivalenti quando il titolare manca. Il controllo che ammette la stessa famiglia pareggia in 81 casi TR.'),
 ('AMPL','Ampiezza','Evitare di sostituire la graduatoria di ripiego con la sola probabilità di rialzo estremo.'),
 ('P','Segno','La sola probabilità oltre il 50% non basta a invertire il favorito con regolarità.'),
 ('V','Vantaggio netto','La direzione cambia fra TR e il campione completo. Il dimezzamento sul doppio calo costa 2,20 punti su TR.'),
 ('C','Concordanza','Confrontare C con e senza inversione sulla stessa coppia e sugli stessi pesi.'),
 ('MOM','Graduatoria','Il solo momentum a 63 sedute come ripiego ha la penalità più ampia su TR.'),
 ('NO_CLUSTER','Rosa','Lasciare libera la scelta del cluster nel ripiego, mantenendo il controllo delle famiglie.'),
 ('NO_F7','Scambio finale','Il segnale ha pochi casi decisivi sui panieri TR. Il catalogo intero dà un esito diverso.'),
 ('base:cost','Costi','Misurare spread e commissioni eseguibili prima di ottimizzare la soglia del segnale.'),
 ('NO_CAP','Dipendenza','Studiare il tetto separatamente dalla riserva e dalla protezione shock.'),
 ('PARI','Pesi','Mantenere il 50/50 come confronto per TR. Controllare anche il costo di concentrare il favorito.'),
 ('NO_BRAKE','Uscita','Preservare il Freno come controllo. Togliere TRAIL riduce anche il rendimento e aumenta la perdita su TR.'),
 ('WAIT4','Rientro','L’attesa fissa di quattro sedute peggiora i due indicatori su TR.'),
 ('base:joint','Esecuzione','Ripetere ogni variante con ritardo, costo doppio ed extra sugli stop.')]
lst=[]
for j,(code,label,idea) in enumerate(interpret,1):
 x=layer.loc[('TR',code)];y=layer.loc[('TUTTI',code)]
 assert x.id=='L%02d'%j
 lst.append(('warn' if j in [10,15] else '',[x.id+' · '+label+'<small>'+x.prova+'</small>',pp(y.diffMed),pp(x.diffMed),pp(x.deltaDD),str(int(x.vince))+' / '+str(int(x.pari))+' / '+str(int(x.perde)),'<div class="note">'+idea+'</div>']))
layers=tab('Un cambio alla volta|CAGR 270|CAGR TR|P90 TR|V / P / S TR|Lettura per la ricerca',lst)
curves=read('finestre_extra')
ar=read('anni_extra').query("fase=='verifica'")
extra=read('appaiati_extra').query("fase=='verifica' and ref=='UNICA'").set_index(['area','modello'])
pack={}
for area in ['TR','TUTTI','EU','USA']:
 pack[area]={}
 for k in raw.modello.unique():
  v=get(k,area);f=curves[(curves.area==area)&(curves.modello==k)].sort_values('inizio').med
  w=ar[(ar.area==area)&(ar.modello==k)].sort_values('anno').medRend
  assert len(f)==47 and len(w)==5
  tr=extra.loc[(area,k)] if k!='UNICA' else None
  pack[area][k]=dict(line=np.round(f.to_numpy()*100,4).tolist(),year=np.round(w.to_numpy()*100,4).tolist(),m=[round(v[t]*100,5) for t in ['med','p10','dd90','cost','lag','joint','senza']],count=[int(v[t]) for t in ['vince','entro1','n','vince12']],drop=[tr.mesiTolti,round(tr.logSenza3*100,3),int(tr.vinceSenza3),int(tr.vince24)] if k!='UNICA' else [])
opts=''.join('<option value="'+k+'"'+(' selected' if k=='R3' else '')+'>'+title.get(k,k)+'</option>' for k in pack['TR'])
src='https://github.com/AM1975MA/Test/blob/4cf135641990ab724bc9a629b34f7488922eeb74/research/perseo_20261124/et/et184/'
h='''<!doctype html><html lang="it"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ET184 · Modelli, componenti e Trade Republic</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f4f4;color:#163244;font:16px/1.53 system-ui,-apple-system,Arial,sans-serif;font-variant-numeric:tabular-nums}h1,h2,h3,p{margin:0 0 14px}h1,h2,h3{line-height:1.13;letter-spacing:-.03em}h1{font-size:clamp(34px,5vw,56px);max-width:880px}h2{font-size:clamp(23px,3vw,32px)}h3{font-size:21px;margin-top:24px}p{max-width:940px}a{color:#08665d;text-underline-offset:3px}header{background:#102e41;color:#fff;border-top:6px solid #31b79b}header>div,main,nav{max-width:1130px;margin:auto;padding:28px 25px}header>div{padding-top:40px;padding-bottom:38px}header p{font-size:18px;color:#d5e7ee}nav{display:flex;gap:22px;overflow:auto;white-space:nowrap;font-size:14px;padding-block:16px;font-weight:650}nav a{text-decoration:none}main{padding-top:0}section{border:1px solid #dce5e7;background:white;padding:28px 30px;border-radius:12px;margin-bottom:18px}.tag{font-weight:730;font-size:12px;letter-spacing:.11em;text-transform:uppercase;color:#0c7769;margin-bottom:11px}header .tag{color:#7fe4cf}small,.small{display:block;color:#506977;font-size:13px;font-weight:400;line-height:1.48}.cards,.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.cards>div{background:#204256;border-radius:9px;padding:14px 18px;font-size:14px;color:#dcebef}.cards b,.stats b{font-size:30px;line-height:1.3;letter-spacing:-.035em;display:block}.cards b{color:#fff}.stats>div{background:#edf5f4;padding:12px 16px;border-radius:9px}.stats b{color:#096858}strong{font-weight:700}.scroll,.chart{overflow:auto;margin:15px 0 12px}.scroll{border:1px solid #e1e9e9;border-radius:8px}table{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap}td,th{padding:10px 12px;text-align:right}th{background:#e8eef0;color:#365465;font-size:12px}td{border-top:1px solid #e7ebed}td:first-child,th:first-child{text-align:left;font-weight:620}tr.good{background:#e7f6ed}tr.warn{background:#fff3df}tr.light{background:#f1f5f7}.note{text-align:left;white-space:normal;min-width:255px;font-size:13px}td:first-child small{max-width:240px;white-space:normal}.hint{background:#edf5f4;padding:16px 19px;border-left:4px solid #128576;font-size:15px;margin-top:15px}.selector{display:grid;grid-template-columns:1fr 1.4fr;gap:15px;margin:17px 0}label{font-weight:650;font-size:14px}select{display:block;width:100%;background:#fff;color:#0d3545;border-radius:6px;border:1px solid #96b0ba;font:inherit;padding:12px 7px;margin-top:4px}svg{display:block;width:100%;min-width:620px}.legend{font-size:14px;font-weight:650;margin:15px 0 0}.legend b{color:#087b6b}.legend span{color:#627c94}.foot{color:#57727b;font-size:13px;margin:17px 0}details{margin-top:13px}summary{cursor:pointer;font-weight:680;color:#0c7163}
@media(max-width:680px){header>div,main,nav{padding:18px 12px}main{padding-top:0}section{padding:18px 14px}.cards,.selector{grid-template-columns:1fr;gap:9px}.cards>div{padding:13px}.cards b{font-size:23px;float:right;margin-left:10px}.stats{gap:5px}.stats>div{padding:8px 6px;font-size:12px}.stats b{font-size:19px}.stats small{font-size:11px}body{font-size:15px}th,td{font-size:13px;padding:9px}.note{min-width:205px}}
@media print{body{background:white}nav,.selector{display:none}.scroll,.chart{overflow:visible}section{border:0;padding:13px 0}table{font-size:10px}td,th{padding:6px;font-size:10px}td small,.note{font-size:10px}tr,h2,.cards{break-inside:avoid}h2,h3{break-after:avoid}}
</style></head><body>
<header><div><div class="tag">Perseo &nbsp; / &nbsp; ET184 &nbsp; · &nbsp; 21 dicembre 2026</div><h1>Quale modello regge cambiando i panieri e il periodo?</h1>
<p>Trade Republic è la destinazione operativa futura. USA ed Europa servono da confronto. I modelli cambiano posizione in classifica al variare delle date. Nessuno dimostra una superiorità statistica.</p>
<div class="cards"><div><b>0 su 276</b>Differenze significative dopo la correzione, sia sui 270 sia su TR</div><div><b>33,43%</b>S11 · CAGR mediano più alto sui 90 TR. Perdita P90 del 47,51%</div><div><b>31,75%</b>R3 · Due quote uguali. Perdita P90 del 35,02% sui 90 TR</div></div></div></header>
<nav><a href="#tr">01 · Conto TR</a><a href="#esplora">02 · Finestre</a><a href="#test">03 · Statistica</a><a href="#scelte">04 · Selezione</a><a href="#strati">05 · 15 componenti</a><a href="#prove">06 · Controlli</a></nav>
<main><section id="tr"><div class="tag">01 / 3 gennaio 2022 – 2 novembre 2026</div><h2>Crescita e perdita sui 90 panieri TR di verifica</h2>
<p>I 900 panieri individuali comprendono 300 repliche per area. Per ogni quota di catalogo del 40, 60 e 80%, 70 repliche hanno guidato la scelta e 30 la verifica. Sono quindi 630 e 270, di cui 210 e 90 TR. I risultati sono simulati in valuta locale, dopo gli attriti e prima delle imposte.</p>
'''+main+'''
<p class="small">P10 del CAGR e P90 della perdita massima individuano le code sfavorevoli della distribuzione. «Vince» conta i panieri con CAGR più alto di UNICA. «Rischio» conta quelli in cui la perdita massima non supera quella di UNICA di oltre un punto in ciascuno dei quattro scenari. Lo stress combina 30 punti base per lato, una seduta di ritardo e altri 10 punti base sugli stop.</p>
<div class="hint"><b>Due confronti da mantenere.</b> R2 privilegia il favorito con i pesi F7, normalmente 2/3 e 1/3, e usa la concordanza. R3 assegna metà della quota investibile a ciascun ETF, prima delle protezioni. Rispetto a S11 riduce la perdita P90 di 12,49 punti, rinunciando a 1,69 punti di CAGR. Solo 43 panieri su 90 rispettano però il precedente limite di rischio. R2 e R3 sono approfondimenti decisi dopo la prima lettura.</div>
<h3>Quanto conta il catalogo scelto?</h3>'''+cross+'''
<p class="small">Il dato sui 270 riunisce i CAGR dei singoli conti. Le tre aree hanno lo stesso numero di repliche. Il catalogo TR al 100% è un singolo percorso, separato dai panieri ridotti. Le regole adottate a livello di intero conto possono cambiare anche se cambiano soltanto pochi ETF.</p>
<p>Sul catalogo TR intero S10 e S11 sono entrambi vicini al 60,89%. E14 ottiene il 54,44% con perdita massima del 26,25%. R2 e R3 scendono rispettivamente al 53,65% e al 49,91%. Questo scarto suggerisce di affiancare sempre il conto completo alle prove per sottoinsiemi.</p></section>
<section id="esplora"><div class="tag">02 / Esplorazione interattiva</div><h2>Il vantaggio si ripete cambiando data?</h2>
<p>Confronta 20 regole e controlli con UNICA. Ogni punto rappresenta il rendimento composto mediano di una finestra di dodici mesi. Due finestre consecutive condividono undici mesi. Le curve descrivono la sensibilità alle date.</p>
<div class="selector"><label>Panieri di verifica<select id="market"><option value="TR">Trade Republic · 90</option><option value="USA">USA · 90</option><option value="EU">Europa · 90</option><option value="TUTTI">Tre aree · 270 conti</option></select></label><label>Regola da confrontare<select id="rule">'''+opts+'''</select></label></div>
<div class="stats" id="stats" aria-live="polite"></div><div id="legend" class="legend"></div>
<div class="chart"><svg id="plot" viewBox="0 0 930 305" role="img" aria-label="Rendimento mediano per data iniziale della finestra di dodici mesi"></svg></div>
<div id="years"></div><div id="costs"></div><p class="small" id="drop"></p>
<noscript>Per cambiare modello, aprire il file HTML in un browser con JavaScript attivo.</noscript>
</section>
<section id="test"><div class="tag">03 / Inferenza statistica</div><h2>Le differenze osservate restano incerte</h2>
<p>Tra 24 modelli ci sono 276 coppie. Ho valutato gli stessi confronti sui 270 panieri e sui 90 TR, correggendo insieme i 552 scarti. Nessun intervallo simultaneo al 95% esclude lo zero, anche con blocchi di tre o dodici mesi. I dati non consentono di dichiarare equivalenti i modelli.</p>
'''+signif+'''
<p class="small">Dati in punti percentuali di CAGR. Il primo intervallo è il percentile semplice dei 4.000 ricampionamenti. Il secondo tiene conto della ricerca fra alternative. Le prime tre righe appartengono alla famiglia principale. Le ricomposizioni R hanno una famiglia separata ed esplorativa di 36 confronti.</p>
<p>S11 contro A11 su TR ha appena 0,59 punti di vantaggio tra mediane, 50 vittorie e 40 sconfitte. S00 contro S10 sui 270 ha 20 vittorie, 227 parità e 23 sconfitte. Omettendo luglio 2022 dai rendimenti già realizzati, entrambi i margini diventano negativi.</p>
<h3>La concordanza è specifica di TR?</h3>
<p>In ogni confronto si cambia un solo fattore. Gli scarti sotto sono le mediane, in punti, degli effetti tra configurazioni. Un aumento del P90 significa una perdita più profonda.</p>'''+fac+'''
<p>Su TR la concordanza C migliora 80 combinazioni su 80 nei 90 panieri di verifica, 43 su 80 nei 210 di scelta, 74 su 80 nei 300 complessivi e 16 su 80 nel catalogo intero. Tra gli 80 confronti di verifica risultano positivi tutti nel 2024, 27 nel 2025 e 42 nei primi dieci mesi del 2026. Sono repliche dello stesso periodo e delle stesse coppie di partenza.</p>
<p>Confrontando direttamente S11 e S10, C aumenta la mediana TR di 2,75 punti, con 48 vittorie su 90. Togliendo settembre e ottobre 2024 e marzo 2025, i tre mesi di maggior contributo logaritmico medio, le vittorie diventano 42. Nessuno dei nove effetti mediati sulle configurazioni risulta significativo dopo la correzione sui 45 confronti, compreso il divario fra TR e le altre aree.</p></section>
<section id="scelte"><div class="tag">04 / Selezione prima del riscontro</div><h2>Una scelta ottimizzata sulle finestre ha deluso</h2>
<p>Ho congelato la regola per ogni criterio prima di esaminare le nuove misure sui 270 panieri. La stabilità misura la mediana delle 47 mediane a dodici mesi. V sceglie il secondo ETF quando la previsione del vantaggio netto è positiva. S10 è la scelta che massimizza il CAGR mediano a periodo intero.</p>'''+fix+'''
<p>Il criterio a finestre sui 630 seleziona V. Sui 270 il suo punteggio di stabilità passa dal 22,02% al 16,21% e il CAGR mediano arriva al 22,48%. S10 raggiunge il 27,48%. Nella selezione vincolata solo F7 e UNICA contengono l’aumento del P90 entro un punto su ciascuna area in tutti gli scenari. Il limite storico per singolo conto è più severo.</p>
<h3>Selezione annuale basata sul passato</h3>'''+annual+'''
<p class="small">Rendimenti cumulati mediani nel singolo tratto. Ogni gennaio la scelta utilizza dati fino all’apertura di novembre precedente. Queste righe confrontano regole già in corso. Non rappresentano una curva ottenuta cambiando conto senza costi. Anche nella selezione da USA ed EU le previsioni P e V possono avere appreso da osservazioni TR già mature.</p>
<details><summary>Come leggere i codici</summary><p>A, B, D e S rappresentano E0244, E0444, E0344 con protezione shock ed E0344 senza shock. Prima cifra per l’ultimo scambio F7, seconda per la concordanza C, uno quando attiva. Le ricomposizioni mantengono i titolari F7, la riserva, TRAIL corretto, Freno e rientro adattivo. Sono privi di tetto di crisi e vincolo di cluster nel ripiego. Le cinque cifre dopo il trattino basso rappresentano nell’ordine vincolo di cluster nel ripiego, ultimo scambio F7, C, tetto di crisi, shock.</p><p>R0 e R1 adottano la selezione di S10 con i pesi di E14, con C attiva solo in R1. R2 toglie la conferma del peso, R3 divide in parti uguali e disattiva l’inversione. R4 parte da R1 e alza al 55% la soglia di probabilità. Tutti i pesi sono anteriori alle riduzioni di esposizione. E0414 resta incluso in versione standard, con C e nelle 160 combinazioni fattoriali.</p></details></section>
<section id="strati"><div class="tag">05 / Verifica dei 15 componenti</div><h2>Dove intervenire sulla strategia</h2>
<p>Ogni riga confronta una variante con E0444 standard. Le prime tre colonne numeriche sono scarti in punti percentuali. V, P e S contano vittorie, parità e sconfitte su TR. I giudizi servono a scegliere le verifiche successive. L’archivio riporta i 42 confronti, comprese le varianti intorno a B10.</p>
'''+layers+'''
<p><b>Costi.</b> Passare da 15 a 30 punti base per lato, a parità di ticket, è l’unica variazione con effetto rilevabile dopo correzione nei 42 confronti per due campioni a sei mesi. Perdita di 4,47 punti di CAGR sui 270 e di 5,73 punti su TR. Su TR la significatività viene meno con blocchi di dodici mesi. L’effetto di un costo simulato non prova una capacità previsionale.</p>
<p><b>Previsione.</b> Con il selettore standard, dal 2024 su TR sono valutabili 3.767 decisioni su 3.870. Con C la frequenza di scelta del vincitore lordo sale dal 47,09% al 51,77%. L’errore quadratico di P è 0,25465 contro 0,25000 assegnando sempre il 50%. L’errore del vantaggio netto V è 0,002047 contro 0,002039 stimando zero. Conviene verificare calibrazione e costi delle inversioni prima di aumentare il peso della previsione.</p></section>
<section id="prove"><div class="tag">06 / Riscontri e limiti</div><h2>Cosa resta da dimostrare</h2>
<p>UNICA resta il riferimento ed E14 la candidata precedente. Terrei R3 come confronto semplice per i panieri TR e R2 come verifica del contributo della previsione. Su finestre di 24 mesi R3 supera la mediana di UNICA in 12 casi su 35 e R2 in 13. Prima di attribuire il risultato a una regola, occorre verificare su date nuove anche il catalogo intero e sostituire i costi ipotizzati con condizioni eseguibili.</p>
<p>Il periodo era già noto. La simulazione mantiene la storia del conto dal 2020. Riutilizza disponibilità, anagrafiche, priorità e segnali di origine ET182. La reperibilità in ciascuna data, le esposizioni comuni fra aree e gli effetti fiscali restano limiti. Un’apertura per seduta può non rilevare le peggiori perdite infragiornaliere. Il ricampionamento mantiene le decisioni già realizzate e ricombina gli stessi mesi per tutti, senza riaddestrare la strategia. La correzione copre le famiglie dichiarate in questa prova.</p>
<p>La replica integrale ha riprodotto i 40 file di risultati. Le 14 scelte sono state ricalcolate in modo indipendente. I controlli delle esecuzioni hanno confrontato patrimoni, quantità, commissioni e stop nei 18.060 conti base del gruppo di diagnosi e in altri 4.914 conti sotto stress. Nella verifica senza integrazioni D2 sono rimasti fissi i segnali a monte.</p>
<div class="foot"><a href="'''+src+'''PIANO.md">Piano e fonti</a> · <a href="'''+src+'''SCELTE.md">Scelte fissate</a> · <a href="'''+src+'''REVISIONE.md">Revisione</a> · <a href="'''+src+'''out/coppie.csv">Tutti i confronti</a> · <a href="https://doi.org/10.1111/j.1468-0262.2005.00615.x">Romano e Wolf, 2005</a></div>
</section>
</main><script>
const data='''+json.dumps(pack,separators=(',',':'),ensure_ascii=False,allow_nan=False)+''';
const $=id=>document.getElementById(id),pc=v=>v.toFixed(2).replace('.',',')+'%',pp=v=>(v>0?'+':'')+v.toFixed(2).replace('.',',');
function table(keys,rows){
 return '<div class="scroll"><table><thead><tr>'+keys.map(k=>'<th>'+k+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr><td>'+r[0]+'</td>'+r.slice(1).map(z=>'<td>'+pc(z)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
}
function draw(){
 const a=$('market').value,k=$('rule').value,t=data[a][k],u=data[a].UNICA,one=k==='UNICA';
 $('stats').innerHTML='<div>CAGR mediano<b>'+pc(t.m[0])+'</b><small>UNICA '+pc(u.m[0])+'</small></div><div>Perdita P90<b>'+pc(t.m[2])+'</b><small>UNICA '+pc(u.m[2])+'</small></div><div>Vittorie<b>'+(one?'—':t.count[0]+'/'+t.count[2])+'</b><small>'+(one?'Riferimento':t.count[3]+'/47 finestre')+'</small></div>';
 $('legend').innerHTML='<b>━ '+k+'</b> '+(one?'':'&nbsp;&nbsp; <span>┅ UNICA</span>')+' &nbsp; · &nbsp; Mese di inizio della finestra';
 const lo=Math.floor(Math.min(0,...t.line,...u.line)/20)*20,hi=Math.ceil(Math.max(10,...t.line,...u.line)/20)*20;
 const X=i=>66+i*840/46,Y=v=>265-(v-lo)*240/(hi-lo);
 let g='<g fill="#4a6678" font-size="13">';
 for(let v=lo;v<=hi;v+=20*Math.ceil((hi-lo)/140))g+='<path d="M66 '+Y(v)+'h840" stroke="#dbe5e8"/><text x="54" text-anchor="end" y="'+(Y(v)+4)+'">'+v+'%</text>';
 g+='<path d="M66 '+Y(0)+'h840" stroke="#94a7ae"/>';
 for(let v=0;v<=36;v+=12)g+='<text x="'+X(v)+'" y="291">Gen '+(2022+v/12)+'</text>';
 g+='<text x="906" text-anchor="end" y="291">Nov 2025</text></g>';
 function line(s,color,dash){
 return '<polyline points="'+s.map((v,i)=>X(i)+','+Y(v)).join(' ')+'" fill="none" stroke="'+color+'" stroke-width="3" stroke-linejoin="round" stroke-dasharray="'+dash+'"/>';
 }
 if(!one)g+=line(u.line,'#71889b','6 5');
 g+=line(t.line,'#058270','none');
 t.line.forEach((v,i)=>{g+='<circle cx="'+X(i)+'" cy="'+Y(v)+'" r="3" fill="#087b6b"><title>'+String(i%12+1).padStart(2,'0')+'/'+(2022+Math.floor(i/12))+' · '+k+' '+pc(v)+' · UNICA '+pc(u.line[i])+'</title></circle>'});
 $('plot').innerHTML=g;
 const rows=one?[[k,t]]:[[k,t],['UNICA',u]];
 $('years').innerHTML=table(['Periodo','2022','2023','2024','2025','2026 · 10 mesi'],rows.map(([n,s])=>[n,...s.year]));
 $('costs').innerHTML=table(['CAGR','Base','Costi doppi¹','Ritardo','Stress','Senza integrazioni'],rows.map(([n,s])=>[n,s.m[0],...s.m.slice(3)]));
 $('drop').textContent='¹ Raddoppia il costo percentuale, rimane fisso il ticket. '+(one?'':('Il modello supera la mediana di UNICA in '+t.drop[3]+' finestre su 35 a 24 mesi. Escludendo i tre mesi più favorevoli al vantaggio medio ('+t.drop[0]+'), batte UNICA in '+t.drop[2]+' panieri su '+t.count[2]+'. È una diagnosi a decisioni congelate.'));
}
$('rule').addEventListener('change',draw);$('market').addEventListener('change',draw);draw();
</script></body></html>'''
target=Path(sys.argv[1]) if len(sys.argv)>1 else root/'Perseo_ET184.html'
target.write_text(h,encoding='utf-8')
