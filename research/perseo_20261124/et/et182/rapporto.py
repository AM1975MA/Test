from pathlib import Path
import pandas as pd,numpy as np, json,html,sys
O=Path(__file__).resolve().parent/'out'
def read(file):return pd.read_csv(O/(file+'.csv'))
def join(a,b):
 x,y=read(a),read(b)
 return pd.concat([x[~x.name.isin(y.name)],y],ignore_index=True)
def score(v,d=2):return f'{100*v:.{d}f}'.replace('.',',')
def perc(v,d=2):return score(v,d)+'%'
def diff(v):return ('+' if v>0 else '')+score(v)
def tab(head,body,wide=False):
 return '<div class="scroll"><table class="'+('long' if wide else '')+'"><thead><tr>'+''.join('<th>'+v+'</th>' for v in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr class="'+c+'">'+''.join('<td>'+str(s)+'</td>' for s in r)+'</tr>' for c,r in body)+'</tbody></table></div>'
names={'UNICA':'UNICA','F7':'F7','E14':'E14','E0013':'E0013','E0414':'E0414','E14+C':'E14 + C','E0013+C':'E0013 + C','E0414+C':'E0414 + C','base':'E0444 standard','MAIN':'E0444 primaria','E0244_F7':'E0244 con F7','EXTRA':'E0244 scelta estesa','MAX900':'E0344 con shock¹','M_no_shock':'E0444 senza shock¹','POST':'E0344 massimo¹'}
def color(n):return {'EXTRA':'green','POST':'gold','UNICA':'grey','MIX':'green'}.get(n,'')
g=join('sintesi','confronti').set_index(['name','scenario'])
f=join('selezione_verifica','confronti_fase').set_index(['name','split'])
s=join('per_mercato','confronti_mercato').set_index(['name','market'])
keys=['UNICA','E14','E0414','E0414+C','MAIN','EXTRA','POST']
t0=[];t1=[];t2=[];t3=[]
for k,n in names.items():
 a=g.loc[k,'base']
 t0.append((color(k),[n,perc(f.loc[(k,'train'),'med']),perc(f.loc[(k,'valid'),'med']),'<b>'+perc(a.med)+'</b>',perc(a.p10),perc(a.dd90),perc(a.win,1) if k!='UNICA' else '—']))
 t1.append((color(k),[n,*[perc(s.loc[(k,m),'med']) for m in ['USA','EU','TR']],perc(a['mean']),perc(a.p25),perc(a.p75),perc(a.p90)]))
 t2.append((color(k),[n,*[perc(g.loc[(k,z),'med']) for z in ['base','cost','lag','joint']],str(a.orders).removesuffix('.0').replace('.',','),str(round(a.turnover,1)).replace('.',',')+'×']))
 if k in keys:
  t3.append((color(k),[n,diff(a.diffMedians),diff(a.medDelta),perc(a.medianDD),perc(a.dd90),perc(a.negative,1)]))
ly=[]
for i,x in read('layer').groupby('id'):
 rows=[]
 for t in x.itertuples():
  rows.append('<span>'+html.escape(t.prova)+' <b class="'+('positive' if t.diffMedians>0 else 'negative')+'">'+diff(t.diffMedians)+'</b></span>')
 ly.append(('',[i+' · '+x.layer.iloc[0],'<br>'.join(rows),x.lettura.iloc[0]]))
m=read('misti_comuni').set_index(['name','mix','split'])
mix=[]
for j in ['USA','EU','TR','EU+TR','USA+EU','USA+TR','MIX']:
 a=m.loc[('EXTRA',j,'all')]
 mix.append((color(j),[j if j!='MIX' else 'Un terzo per area',perc(a.med),perc(a.p10),perc(a.dd90),perc(m.loc[('UNICA',j,'all'),'med']),perc(m.loc[('EXTRA',j,'valid'),'med']),perc(m.loc[('POST',j,'all'),'med'])]))
vals=pd.concat([pd.read_csv(O/x) for x in ['conti.csv.gz','post_conti.csv.gz','pareggio.csv.gz']],ignore_index=True)
vals=vals[(vals.scenario=='base')&(vals.r>0)&vals.name.isin(names)].copy()
series={}
for k in names:
 v=vals[vals.name==k].set_index(['market','r']).reindex(pd.MultiIndex.from_product([['USA','EU','TR'],range(1,301)]))
 assert len(v)==900 and v.cagr.notna().all()
 series[k]=(v[['cagr','dd']].values*100).round(7).tolist()
options=''.join('<option value="'+k+'" '+('selected' if k=='EXTRA' else '')+'>'+n+'</option>' for k,n in names.items())
src='https://github.com/AM1975MA/Test/tree/45ad9c2c6a8a4f6f1f624173f6b1b253b3772844/research/perseo_20261124/et/et182/'
h='''<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET182 · 900 panieri</title><style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f4;color:#172f39;font:16px/1.53 system-ui,sans-serif;font-variant-numeric:tabular-nums}header{background:#102e3b;color:white}header>div,main{max-width:1100px;margin:auto;padding:28px 30px}
header>div{padding-top:38px;padding-bottom:38px}h1{font-size:clamp(29px,4.7vw,50px);line-height:1.09;max-width:830px;letter-spacing:-.04em;margin:19px 0}h2{font-size:clamp(22px,3vw,30px);letter-spacing:-.025em;line-height:1.18;margin:5px 0 16px}h3{margin:22px 0 8px}p{margin:12px 0;max-width:89ch}header p{color:#d5e5e9}small,.small{font-size:13px;color:#516972}.over{letter-spacing:.13em;text-transform:uppercase;font-size:12px;font-weight:750;color:#006e65}header .over{color:#8ce5ce}
section{padding:24px 26px;background:#fff;margin:0 0 20px;border-radius:12px;border:1px solid #dfe7e5}a{color:#05655f}nav{display:flex;gap:8px 18px;flex-wrap:wrap;margin-top:24px}nav a{font-size:14px;color:#c0efe5}strong{font-weight:730}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:0 0 20px}.card{border-radius:11px;padding:20px;background:#fff;border-top:4px solid #6f8796}.card:nth-child(2){border-color:#008675}.card:nth-child(3){border-color:#c28728}.val{font-size:clamp(30px,4vw,42px);line-height:1.25;font-weight:740;letter-spacing:-.04em}
.green{background:#e1f4ef;color:#004e46}.gold{background:#fff1d9;color:#74470c}.grey{background:#edf1f3}.note{border-left:4px solid #c28728;padding:12px 16px;margin:18px 0;background:#fffaed}.scroll{overflow:auto;margin:15px 0 6px}table{border-collapse:separate;border-spacing:0;width:100%;font-size:14px;white-space:nowrap}th,td{text-align:right;border-bottom:1px solid #e0e6e5;padding:9px 10px}th{font-size:12px;background:#173846;color:#fff}td:first-child,th:first-child{text-align:left;font-weight:650}tr:hover td{background:#ecf5f9}.long{white-space:normal;min-width:685px}.long td,.long th{text-align:left;vertical-align:top}.long td:first-child{width:21%}.long td:nth-child(2){width:43%}.positive{color:#007060}.negative{color:#9e4827}
.form{display:flex;gap:10px;flex-wrap:wrap;margin:15px 0}label{flex:1;min-width:145px;font-size:13px;font-weight:650}select{font:inherit;width:100%;padding:10px 6px;color:#143845;border:1px solid #b5c7c9;background:#f7faf9;border-radius:6px;display:block;margin-top:4px}#chart{overflow:auto}#chart svg{min-width:560px;width:100%;display:block}#figs{display:flex;gap:10px 24px;flex-wrap:wrap;padding:16px;background:#eef5f3}#figs b{display:block;font-size:22px;letter-spacing:-.03em}.legend{display:flex;gap:22px;color:#46636c;font-size:13px;flex-wrap:wrap}.legend i{display:inline-block;width:11px;height:11px;margin-right:5px}.foot{padding:5px 5px 30px;font-size:13px}summary{cursor:pointer;font-weight:650;margin-top:16px}
@media(max-width:680px){header>div,main{padding:20px 12px}.cards{grid-template-columns:1fr;gap:7px}.card{padding:12px 15px;border-top-width:3px}.val{float:right;font-size:27px;margin-left:10px}.card small{display:block;font-size:12px}section{padding:17px 13px}table{font-size:13px}th,td{padding:8px}body{font-size:15px}label{min-width:118px}#figs{font-size:12px}.scroll{border-right:1px solid #dce5e4}}
@media print{body{background:white;font-size:11pt}nav,.form{display:none}section{border:0;padding:10px;break-inside:avoid}header{color:#102e3b;background:white}header p,header .over{color:#173846}table{font-size:10px}td,th{padding:5px}main{padding:0}tr{break-inside:avoid}.long{min-width:0}*{print-color-adjust:exact}}
</style></head><body><header><div><div class="over">Perseo &nbsp; / &nbsp; ET182 &nbsp; · &nbsp; 21 dicembre 2026</div>
<h1>Quanto regge la strategia cambiando gli ETF disponibili?</h1>
<p>900 panieri, 15 componenti e 20.000 configurazioni. E0244 migliora il CAGR mediano in tutti e nove i gruppi per mercato e dimensione. Il rischio di perdita aumenta e il vantaggio dipende da pochi mesi.</p>
<nav><a href="#scelta">Selezione</a><a href="#dist">Distribuzione</a><a href="#pesi">Regole</a><a href="#strati">15 componenti</a><a href="#mix">Misti</a><a href="#tenuta">Robustezza</a><a href="#metodo">Metodo</a></nav></div></header>
<main><div class="cards">
<div class="card"><div class="val">21,98%</div><b>UNICA</b><small>Riferimento · perdita P90 del 35,98%</small></div>
<div class="card"><div class="val">27,39%</div><b>E0244</b><small>Scelta sui 630 · 27,02% sui 270</small></div>
<div class="card"><div class="val">28,10%</div><b>E0344</b><small>Massimo sullo storico già esaminato</small></div></div>
<section id="scelta"><div class="over">01 / Risultati netti degli attriti</div><h2>Due scelte prima della verifica e un massimo a posteriori</h2>
<p>Dal 3 gennaio 2022 all’apertura del 2 novembre 2026. Si misura la mediana dei tassi di crescita annua composta dei singoli conti. Le tre aree hanno lo stesso numero di osservazioni. I valori sono simulati in valuta locale, prima delle imposte.</p>
'''+tab('Regola|Scelta · 630|Verifica · 270|CAGR · 900|P10 CAGR|Perdita P90|Vince su UNICA',t0)+'''
<p class="small">¹ Configurazioni evidenziate dopo l’apertura delle 270 composizioni. Le loro colonne 630 e 270 descrivono sottogruppi già osservati. La perdita P90 è il 90° percentile delle massime perdite da un picco, in valore assoluto. Un valore più basso è preferibile. C indica concordanza.</p>
<div class="note"><strong>Verdetto di ricerca.</strong> E0244 supera UNICA in 778 conti. Tra queste vittorie, 656 comportano oltre un punto di aggravamento della perdita massima in almeno uno dei quattro scenari. Solo 122 panieri su 900 soddisfano insieme l’obiettivo di crescita e il limite di rischio. UNICA rimane il riferimento ed E14 la candidata precedente.</div>
<p>Sui 630 panieri di scelta la prima griglia seleziona E0444 al 26,10%. Eliminare l’obbligo di un cluster diverso quando si cerca un sostituto e togliere il tetto di crisi porta la primaria al 27,42%. La seconda selezione sceglie E0244 al 27,58%. Entrambe sono state fissate prima di aprire le 270 composizioni rimanenti.</p>
<p>La rimozione della protezione da shock emerge in seguito, per interazione con la ricomposizione. Il massimo di E0344 con shock era 27,55%. Nell’estensione senza shock arriva al 28,10%, con scambio F7 consentito. Il risultato copre le combinazioni esplorate. Non dimostra l’esistenza di un ottimo universale.</p></section>
<section id="dist"><div class="over">02 / Distribuzione</div><h2>Scegli il mercato e la dimensione del paniere</h2><p>Ogni osservazione è un intero percorso di 58 mesi. La moda è una classe di ampiezza pari a 5 punti percentuali. Nelle tre distribuzioni principali la classe più popolata è 20–25%. La mediana e le code distinguono meglio le regole.</p>
<div class="form"><label>Strategia<select id="arm">'''+options+'''</select></label><label>Universo<select id="area"><option value="-1">Tutti</option><option value="0">USA</option><option value="1">Europa</option><option value="2">Trade Republic</option></select></label>
<label>Quota di ETF<select id="size"><option value="-1">Tutte</option><option value="0">40%</option><option value="1">60%</option><option value="2">80%</option></select></label><label>Campione<select id="phase"><option value="-1">900 complessivi</option><option value="0">630 di scelta</option><option value="1">270 di verifica</option></select></label></div>
<div id="figs" aria-live="polite"></div><div id="chart"></div><div class="legend"><span><i style="background:#008573"></i><b id="active">E0244</b></span><span><i style="background:#a6bbc9"></i>UNICA</span><span>Altezza delle barre in percentuale dei panieri</span></div>
<p class="small">La prima e l’ultima classe includono le rispettive code. I filtri agiscono solo sul grafico e sui numeri immediatamente sopra. Le altre tabelle mantengono il proprio campione.</p>
<h3>Le tre aree e la distribuzione complessiva</h3>'''+tab('Regola|USA|Europa|TR|Media|P25|P75|P90',t1)+'''
<p>Passando dal 40 al 60 e all’80% del catalogo, E0244 passa dal 19,89 al 26,96 e al 34,30% mediano. UNICA passa dal 15,15 al 20,96 e al 28,41%. La composizione degli ETF influenza il risultato più della differenza tra le prime due strategie.</p>'''+tab('Regola|Δ mediane · pp|Mediana Δ · pp|Perdita mediana|Perdita P90|CAGR negativo',t3)+'''<p class="small">Δ mediane confronta i due valori centrali. Mediana Δ sottrae prima UNICA sullo stesso paniere e poi calcola la mediana degli scarti. I due calcoli possono dare risultati diversi.</p></section>
<section id="pesi"><div class="over">03 / Ricomposizione</div><h2>Quanto assegnare al favorito</h2>
<p>Si conservano le priorità U109 ammissibili. Per ogni ETF mancante si cerca un equivalente della stessa famiglia, poi si usa la graduatoria ORIG filtrata. Nella ricomposizione il ripiego mantiene famiglie distinte senza imporre un secondo cluster. La stratificazione dei panieri resta attiva.</p>'''+tab('Conferma|Volatilità del favorito|E0444|E0244|E0344',[
 ('',['Assente','Minore o pari','66,67%','66,67%','66,67%']),
 ('green',['Assente','Maggiore o dati scarsi','100%','83,33%','91,67%']),
 ('',['Presente','Minore o pari','100%','100%','100%']),
 ('',['Presente','Maggiore o dati scarsi','100%','100%','100%']),
 ('grey',['Parità iniziale','Qualsiasi','50%','50%','50%'])])+'''
<p>Il favorito nasce dal rendimento relativo degli ultimi 63 giorni con componenti diurne e notturne limitate. La conferma richiede vantaggio relativo a 21 e 126 sedute e dati disponibili anche a 63. Si confrontano le volatilità su 63 sedute, classificando prudenzialmente a parte i casi con meno di 42 osservazioni comuni. I pesi indicano la quota della parte investibile, prima delle protezioni. Il resto va al secondo ETF.</p>
<p>E0244 mantiene riserva, protezione da shock, TRAIL corretto, Freno e rientro adattivo. Rinuncia al tetto di crisi del 66%, alla concordanza e all’ultima sostituzione F7. La primaria E0444 consente F7. Il massimo E0344 consente F7 e disattiva la protezione da shock.</p>
<div class="note"><strong>Il caso F7 merita un controllo separato.</strong> Con e senza l’ultimo scambio F7, E0244 ha la stessa mediana e lo stesso P10 sui 630. Lo spareggio per codice seleziona la versione senza scambio. Sui 900 la distanza è di 0,10 punti, ma su TR al 100% lasciare F7 porta dal 47,66% al 60,45%. Non c’è una ragione robusta per eliminarlo in ogni contesto.</div>
<h3>Perché E0414 e concordanza restano in osservazione</h3>
<p>Con tutti i ticker USA E0414 passa da 69,62 a 75,03% con C. Sui 300 panieri USA scende invece dal 36,15 al 33,52%. Anche in Europa scende dal 17,65 al 17,02%, mentre TR sale dal 27,79 al 28,04%. Sottraendo E0414 paniere per paniere, la mediana dell’effetto di C negli USA è −0,74 punti con VTI e UNG entrambi disponibili, −2,98 con uno solo e −1,83 senza entrambi. Disponibilità e acquisto sono concetti diversi.</p>
<p>Dal 2024 C inverte il favorito se P supera il 50% e V è positivo. Tra i casi misurabili, la singola inversione di E14 produce un guadagno netto nel 46,27% dei casi USA, 47,97% EU e 55,20% TR. Molte repliche condividono la stessa operazione. Queste percentuali motivano l’analisi di TR e non dimostrano capacità predittiva su nuove date.</p></section>
<section id="strati"><div class="over">04 / Analisi dei componenti</div><h2>Che cosa cambia agendo su una sola regola</h2>
<p>I numeri sono differenze di <b>CAGR mediano in punti percentuali</b> rispetto a E0444 standard al 25,87%, sui medesimi 900 panieri. I controlli sui costi e sul calendario misurano la sensibilità. Gli effetti possono interagire e non si sommano.</p>'''+tab("Componente|Modifica e differenza in punti|Lettura",ly,True)+'''
<h3>Ripetizione sulla primaria al 27,37%</h3>
<p>Ripristinare il vincolo di cluster costa 1,33 punti, ripristinare il tetto costa 0,37. Togliere Freno costa 2,23 punti, togliere TRAIL 0,54 e imporre l’attesa fissa 0,93. Con C si perdono 1,74 punti. Disabilitare la protezione da shock aggiunge 0,51 punti, ma il vantaggio appaiato di 0,21 punti ha un intervallo a blocchi da −1,03 a +2,00 punti.</p></section>
<section id="mix"><div class="over">05 / Portafogli misti</div><h2>Quanto costa includere l’Europa</h2>
<p>Per ciascuna taglia si abbinano le repliche con lo stesso numero. Si combinano gli indici dei conti, equiponderati al primo giorno comune del mese. 300 combinazioni, di cui 90 con repliche di verifica. La perdita P90 usa 1.196 date comuni tra le aperture iniziale e finale. Gli orari delle borse restano differenti.</p>'''+tab('Composizione|E0244|P10|Perdita P90|UNICA|E0244 · 90|E0344¹',mix)+'''
<p>Con E0244 passare da USA e TR a tre quote uguali costa 3,71 punti di CAGR mediano. La perdita P90 scende di 7,58 punti. Il P10 del CAGR scende di 1,87 punti. Fra i misti a pesi uguali, USA e TR privilegia la crescita e l’aggiunta dell’Europa riduce le cadute più profonde. Gli USA da soli sono al 35,42%, con una perdita P90 del 42,63%.</p>
<p>Nel misto a tre la primaria E0444 raggiunge il 31,59% e la sua variante esplorativa senza shock il 31,91%. La migliore regola sui singoli panieri non coincide per forza con quella sul misto. Ripetendo 500 abbinamenti casuali entro taglia con E0244, il 95% centrale delle mediane va dal 30,97% al 32,32%. È una sensibilità all’abbinamento.</p>
<p>Europa e TR hanno 139 ISIN comuni. Nei conti E0244 si osserva almeno un ISIN detenuto su entrambi in 3.120 giornate abbinate su 358.800, pari allo 0,87%. Il controllo non rileva esposizioni simili con codici differenti. Solo 4 ISIN USA sono disponibili.</p>
<div class="note"><strong>Ipotesi sul cambio.</strong> I rendimenti sono in valuta locale e il caso base assume cambio costante. Su E0244 a tre, un dollaro in calo del 10% l’anno porta al 26,96%, in aumento del 10% al 35,76%. Con cambio fermo e 30 punti base sul controvalore mosso tra conti si passa al 31,28%. Il calcolo combina conti distinti con commissioni interne già incluse. Un unico paniere di titoli acquistabili in euro richiederebbe prezzi di cambio, accessibilità, regole di esecuzione e deduplicazione comuni.</div></section>
<section id="tenuta"><div class="over">06 / Controprove</div><h2>Il vantaggio si riduce sotto stress</h2>'''+tab('Regola|Base|Costo doppio¹|Ritardo|Congiunto|Ordini|Rotazione annua',t2)+'''
<p class="small">¹ Raddoppia la parte proporzionale da 15 a 30 punti base per lato, con un’unità monetaria fissa per ordine. Ritardo di un’apertura. Congiunto somma costo, ritardo e altri 10 punti base sugli stop. Ordini e rotazione riportano le mediane nello scenario base.</p>
<h3>Tre motivi per mantenere la prova in ricerca</h3>
<p><strong>Pochi mesi incidono molto.</strong> Escludendo per ciascun paniere i suoi tre mesi migliori rispetto a UNICA, il vantaggio mediano di E0244 in rendimento logaritmico annualizzato residuo è +0,04 punti e rimane positivo nel 50,33% dei casi. Il test elimina mesi diversi per conto ed è deliberatamente severo.</p>
<p><strong>I panieri condividono il passato.</strong> Sui 900 la mediana degli scarti E0244 meno UNICA è +5,86 punti. Con 12.000 ricampionamenti sincronizzati a blocchi di sei mesi l’intervallo percentile al 95% è da +0,20 a +12,92 punti. A dodici mesi va da −0,07 a +13,48. La banda simultanea sui primi undici confronti è da −3,57 a +15,29. Queste bande sono condizionali alla scelta già fatta. Non correggono tutte le 20.000 configurazioni.</p>
<p><strong>La selezione cambia col tempo.</strong> Scegliendo annualmente nella griglia iniziale di 1.250 configurazioni e fermando i dati a novembre precedente, emergono E0404, E0400 con C ed E0414. Da gennaio 2024 a novembre 2026 la mediana sulle 270 composizioni è 29,67%, contro il 30,17% di UNICA. Questo controllo riguarda la prima griglia. Non costituisce una prova prospettica delle ricomposizioni.</p>
<p>Per E0414 sul catalogo intero, eliminare la famiglia di XSD negli USA costa 28,94 punti. Le maggiori perdite in Europa e TR sono 5,42 punti per MSCI Poland e 22,52 per MVIS Global Junior Gold Miners. Le 1.533 omissioni di famiglia filtrano le proposte F7 originali. Nel test sui panieri si ricalibra invece la selezione finale dove esistono stime.</p></section>
<section id="metodo"><div class="over">07 / Perimetro e controlli</div><h2>Che cosa si può concludere</h2>
<p>Il test misura la sensibilità alla scelta degli ETF. Le date e una parte dei titoli si ripetono. Le 900 osservazioni non sono 900 storie di mercato indipendenti. Le composizioni 71–100 di ogni taglia e mercato sono rimaste separate sino alla registrazione di entrambe le scelte. Il periodo era già stato utilizzato nelle ricerche precedenti.</p>
<p>Si parte dai cataloghi Q con 76, 159 e 1.848 linee USA, EU e TR. Ogni linea è presente in 40, 60 e 80 repliche su 100 per taglia. Tra i titoli idonei nei singoli mesi, lo scarto massimo dalla quota prevista è 1,05, 4,18 e 2,29 punti. Le etichette TR sono incomplete. I cluster di correlazione si calcolano sull’universo ammissibile prima della maschera. La stratificazione è approssimata e il catalogo storico potrebbe omettere fondi cessati.</p>
<p>Gli ordini, gli stop, i rientri e il patrimonio vengono ricalcolati dopo aver filtrato i titoli. Le priorità, i modelli esterni e i coefficienti del Freno provengono dagli archivi congelati. I segnali P e V sono ristimati trimestralmente dal 2024 su esiti maturi. Il capitale iniziale è 10.000 unità nel 2020, con patrimonio e posizioni già in essere a gennaio 2022. Le regole di crisi possono modificare lo stato iniziale. Si tratta di simulazioni al netto degli attriti espliciti, prima della fiscalità.</p>
<p>Una prima elaborazione che condizionava la disponibilità della previsione a un esito futuro è stata scartata. Tutta la selezione è stata ripetuta prima della lettura della verifica. Nel motore di esecuzione è stato corretto un caso limite del costo fisso. Verificati 96 controlli integrali e 4.437.508 eseguiti su 10.800 conti dal 2020.</p>
<p>Il revisore ha trovato 299 eseguiti TR sui 630 della primaria con aperture ricostruite e riscontro successivo. Eliminando tutti i 112 innesti D2 a identità dei fondi prefissate, E0244 scende al 26,95%, E0344 al 27,47% e UNICA al 21,80%. Questa verifica sul conto lascia aperti la disponibilità originaria dei segnali a monte, la ricostruzione delle cessazioni e il trattamento dei rendimenti totali.</p>
<p><strong>Prossima verifica.</strong> Tenere fisse E0244, E0444 e la variante con F7. Ripetere su nuove date con costi e cambio osservati. Tracciare a parte E0344 senza shock. Nessuna modifica operativa.</p></section>
<div class="foot">Perseo · Ricerca ETF · 21 dicembre 2026 &nbsp;·&nbsp; <a href="'''+src+'''">Codice, piani e tabelle verificabili</a> &nbsp;·&nbsp; <a href="'''+src+'''out/layer.csv">28 controlli sui 15 componenti</a></div></main>
<script>const d='''+json.dumps(series,separators=(',',':'))+''';
const $=id=>document.getElementById(id),fmt=x=>x.toLocaleString("it-IT",{minimumFractionDigits:2,maximumFractionDigits:2})+"%";
const q=(xs,f)=>{const a=xs.slice().sort((x,y)=>x-y),p=f*(a.length-1),k=Math.floor(p);return a[k]+(a[Math.ceil(p)]-a[k])*(p-k)};
function draw(){
 const name=$("arm").value,area=+$("area").value,sz=+$("size").value,ph=+$("phase").value;
 const ids=d.UNICA.map((v,i)=>i).filter(i=>(area<0||Math.floor(i/300)==area)&&(sz<0||Math.floor(i%300/100)==sz)&&(ph<0||+(i%100>=70)==ph));
 const a=ids.map(i=>d[name][i][0]),b=ids.map(i=>d.UNICA[i][0]),dd=ids.map(i=>d[name][i][1]);
 const wt=a.filter((x,i)=>x>b[i]+1e-7).length;
 $("figs").innerHTML=[["Panieri",a.length],["Mediana",fmt(q(a,.5))],["P10",fmt(q(a,.1))],["Perdita P90",fmt(q(dd,.9))],["UNICA",fmt(q(b,.5))],["Vittorie",name=="UNICA"?"—":wt+"/"+a.length]].map(v=>"<span>"+v[0]+"<b>"+v[1]+"</b></span>").join("");
 $("active").textContent=$("arm").selectedOptions[0].text;
 let lists=[a,b].map(xs=>{let h=Array(17).fill(0);for(let x of xs)h[Math.min(16,Math.max(0,Math.floor(x/5)+1))]++;return h.map(x=>100*x/xs.length)});
 const top=Math.max(10,Math.ceil(Math.max(...lists.flat())/10)*10),lab=(x,y,t,anch="middle")=>'<text x="'+x+'" y="'+y+'" text-anchor="'+anch+'" fill="#465f6b" font-size="13">'+t+'</text>';
 let z='<svg viewBox="0 0 885 275" role="img" aria-label="Distribuzione dei CAGR individuali per classi di cinque punti percentuali">';
 for(let k=0;k<=4;k++){let y=213-48*k;z+='<path stroke="#d9e3e6" d="M48 '+y+'H870"/>'+lab(42,y+4,(""+top*k/4).replace(".",",")+"%","end")}
 for(let i=0;i<17;i++){let x=74+48*i;
 const label=i===0?"&lt;0":i===16?"≥75":(i-1)*5+"–"+i*5; z+=lab(x,234,label);
 lists.forEach((g,j)=>{let h=192*g[i]/top;z+='<rect x="'+(x-18+j*18)+'" width="17" y="'+(213-h)+'" height="'+h+'" fill="'+(j?"#a6bbc9":"#008573")+'"><title>'+label+'% · '+(j?"UNICA":$("active").textContent)+' · '+fmt(g[i])+'</title></rect>'})}
 $("chart").innerHTML=z+lab(452,263,"CAGR del paniere (%)")+"</svg>";
}
document.querySelectorAll("select").forEach(s=>s.addEventListener("change",draw));draw()</script></body></html>'''
target=Path(sys.argv[1]) if len(sys.argv)>1 else O.parent.parent/'Perseo_ET182.html'
target.write_text(h,encoding='utf-8')
