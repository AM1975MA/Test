from base183 import *
import base64,html
def read(n):return pd.read_csv(O/(n+'.csv'))
def pc(x):return f'{100*x:.2f}%'.replace('.',',')
def pp(x):return f'{100*x:+.2f}'.replace('.',',')
def name(r):
 if r not in core:return r
 a={'A':'E0244','B':'E0444','D':'E0344','S':'E0344 senza shock'}[r[0]]
 return a+(' + F7' if r[1]=='1' else '')+(' + C' if r[2]=='1' else '')
def tbl(header,data,cl=''):
 return '<div class="scroll"><table class="'+cl+'"><thead><tr>'+''.join('<th>'+v+'</th>' for v in header.split('|'))+'</tr></thead><tbody>'+''.join('<tr class="'+color+'">'+''.join('<td>'+str(s)+'</td>' for s in row)+'</tr>' for color,row in data)+'</tbody></table></div>'
def slim(x):
 return x.set_index(['regola','scelta','campione'])
x=slim(pd.concat([read('statiche'),read('temporali')]))
f=read('frontiera_fissata')
m=read('massimi_descrittivi')
st=pd.read_csv(O/'tutti_scenari.csv.gz').query("campione=='verifica'").set_index(['regola','scelta','scenario'])
ok=read('limite_UNICA').query("campione=='verifica'").set_index(['regola','scelta'])
def v(n,k,tag='verifica'):return x.loc[n,k,tag]
def result(n,k,label,col=''):
 a=v(n,k);p='⅓ · ⅓ · ⅓' if k=='terzi' else a.pesi.replace('/',' · ')
 return (col,[label,p,pc(v(n,k,'scelta').med),'<b>'+pc(a.med)+'</b>',pc(a.p10),pc(a.dd90),str(round(a.both*90))+'/90'])
picks=[('UNICA','terzi','UNICA a terzi','gray'),('A00','terzi','E0244 a terzi',''),('A00','metà','E0244 USA e TR',''),('A00','libera','E0244 libera',''),('A00','lim25','E0244 limite 25%','amber'),('A00','minima','E0244 rischio minimo','mint'),('S00','libera','E0344 libera, senza shock','amber'),('S00','lim25','E0344 limite 25%, senza shock',''),('D00','minima','E0344 rischio minimo','mint'),('B01','terzi','E0444 + concordanza','mint')]
main=tbl('Strategia|USA · EU · TR %|CAGR 210|CAGR 90|P10 90|Perdita P90|Entrambi',[result(*p) for p in picks])
codes=['UNICA','E14','E0414','E0414+C','A00','A10','A01','B10','B01','D00','D10','S10','S00']
t=[]
for n in codes:
 a=v(n,'WF25');b=v(n,'WFterzi');c=v(n,'WFmax')
 t.append(('mint' if n in ['A00','S00'] else '',[name(n),pc(a.med),pc(a.dd90),pc(b.med),pc(b.dd90),pc(c.med),pc(c.dd90)]))
yearly=tbl('Regola|Annuale 25%|Perdita|Terzi|Perdita|Annuale libera|Perdita',t)
z=read('anni_verifica').set_index(['regola','scelta','anno'])
years=[]
for i in range(3):
 y=i+2024
 years.append(('',[str(y) if i<2 else '2026 · 10 mesi',v('A00','WF25').pesi.split('|')[i],pc(z.loc[('A00','WF25',y),'medRend']),pc(z.loc[('A00','WFterzi',y),'medRend']),v('S00','WF25').pesi.split('|')[i],pc(z.loc[('S00','WF25',y),'medRend'])]))
ytable=tbl('Periodo|E0244 · pesi|Rendimento|A terzi|E0344 S · pesi|Rendimento',years)
tests=[('A00','terzi'),('A00','lim25'),('A00','minima'),('D00','minima'),('B01','terzi'),('S00','lim25'),('S00','libera'),('A00','WF25'),('S00','WF25')]
lab={'WF25':'annuale','terzi':'terzi','lim25':'limite 25%','minima':'minimo','libera':'libera'}
def short(n,k):return name(n)+' · '+lab[k]
stress=tbl('Strategia|Base|Costo ×2|Ritardo|Combinato|Senza D2¹|Entro 1 punto',[
 ('mint' if n=='D00' else '',[short(n,k),*[pc(st.loc[(n,k,sc),'med']) for sc in ['base','cost','lag','joint','senza']],str(ok.loc[(n,k),'entro_1pp'])+'/90']) for n,k in tests])
b=read('blocchi').query("blocco==6").set_index(['regola','scelta'])
perm=read('abbinamenti').query("campione=='verifica'").set_index(['regola','scelta'])
diag=[]
for n,k in tests:
 key=(n,'lim23' if n=='A00' and k=='minima' else k)
 if key!=(n,k):assert v(*key).pesi==v(n,k).pesi
 y=b.loc[key,:];p=perm.loc[key,'frequenzaObiettivi'] if key in perm.index else None
 diag.append(('',[short(n,k),pc(p) if p is not None else '—',pc(y.frequenzaObiettivi),pp(y.deltaUnica),pp(y.delta025)+' / '+pp(y.delta975)]))
rob=tbl('Strategia|Abbinamenti|Blocchi|Δ su UNICA|Intervallo 95% · pp',diag)
# I valori completi rimangono nei CSV. Interfaccia in centesimi di punto.
series=[]
for phase in ['scelta','verifica','tutti']:
 g=pd.read_csv(O/f'griglia_{phase}.csv.gz').set_index(['rule','k'])
 g=g.reindex(pd.MultiIndex.from_product([RULES,range(len(WS))]))
 a=g[['med','p10','dd90','both']].values
 assert not np.isnan(a).any() and a.min()>-3 and a.max()<3
 series.append(np.rint(a*10000).astype('<i2'))
data=base64.b64encode(np.stack(series).tobytes()).decode('ascii')
knots=[]
for r in RULES:
 y=f.loc[f.group==r].set_index('budget')
 knots.append([int(y.at[i,'k']) for i in [25,0,100,24]]+[THIRDS,HALF])
options=''.join(f'<option value="{i}"'+(' selected' if n=='D00' else '')+'>'+name(n)+'</option>' for i,n in enumerate(RULES))
src='https://github.com/AM1975MA/Test/tree/91f174994ff396a8dd004f4c90e2dcf6fef65632/research/perseo_20261124/et/et183/'
h='''<!doctype html><html lang="it"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ET183 · Pesi dei tre mercati e limite di perdita</title><style>
*{box-sizing:border-box}body{margin:0;background:#f4f4ef;color:#172e3b;font:16px/1.53 system-ui,sans-serif;font-variant-numeric:tabular-nums}header{background:#122d39;color:#fff}main,header>div{max-width:1120px;padding:26px 30px;margin:auto}header>div{padding-block:36px 32px}.tag{color:#087263;font-size:12px;letter-spacing:.13em;text-transform:uppercase;font-weight:750}header .tag{color:#91dec7}h1{font-size:clamp(32px,5vw,53px);letter-spacing:-.043em;font-weight:720;line-height:1.04;margin:18px 0;max-width:900px}h2{font-size:clamp(22px,3vw,30px);letter-spacing:-.028em;line-height:1.15;margin:6px 0 16px}h3{margin:22px 0 6px;font-size:18px}p{margin:12px 0;max-width:94ch}header p{color:#d8e6e9;max-width:84ch}nav{display:flex;flex-wrap:wrap;gap:8px 20px;font-size:14px;margin-top:24px}nav a{color:#a9e5d7}a{color:#04665c}.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:20px}.card,section{background:white;border:1px solid #dfe4df;border-radius:11px}.card{padding:16px 21px;border-top:4px solid #157d6e}.card:first-child{border-top-color:#bd7220}.big{font-size:36px;letter-spacing:-.035em;font-weight:760;display:block}small,.small{font-size:13px;color:#516674}.card small{display:block}section{padding:24px 26px;margin:0 0 20px}.scroll{overflow:auto;max-width:100%;margin:16px 0 8px}table{width:100%;font-size:14px;white-space:nowrap;line-height:1.37;border-spacing:0;border-collapse:separate}th,td{text-align:right;border-bottom:1px solid #dbe2e2;padding:10px 11px}th{background:#243e4b;color:#fff;font-size:12px}th:first-child,td:first-child{text-align:left;font-weight:640}tr:hover td{background:#e2eef3}.mint{background:#ddf4ec;color:#034e44}.amber{background:#fff1d9;color:#754407}.gray{background:#eef1f4}.note{border-left:4px solid #0a8270;padding:12px 16px;margin:16px 0;background:#eaf6f2}.warn{border-color:#c4802d;background:#fff8e9}details{margin-top:16px}summary{cursor:pointer;font-weight:690}
.controls{display:grid;grid-template-columns:1.25fr 1fr;gap:18px;margin-block:16px}label{font-weight:680;font-size:14px;display:block}input,select{width:100%;min-width:0}select{font:inherit;border:1px solid #afc4c6;border-radius:6px;background:#fff;color:#123543;display:block;padding:11px 6px;margin-top:6px}input{accent-color:#147664;margin:10px 0}output{float:right}#strip{display:flex;overflow:hidden;border-radius:6px;margin:10px 0 14px}#strip>span{display:block;height:16px}#numbers{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}#numbers>div{padding:12px 14px;background:#edf2f2;border-radius:7px}#numbers>div:nth-child(2){background:#dff3ea}#numbers b{font-size:25px;display:block}#numbers small{display:block}.figure{overflow:auto}#plot{min-width:560px;width:100%;display:block}.legend{font-size:13px;color:#415969}footer{font-size:13px;margin:12px 0 30px}
@media(max-width:680px){header>div,main{padding:21px 12px}.cards{grid-template-columns:1fr;gap:8px}.big{font-size:25px;float:right;margin-left:10px}.card{padding:10px 13px}section{padding:18px 13px}body{font-size:15px}table{font-size:13px}td,th{padding:9px}.controls{grid-template-columns:1fr;gap:8px}#numbers{grid-template-columns:1fr;gap:6px}#numbers>div{padding:9px 12px}#numbers b{float:right;font-size:20px}#numbers small{font-size:12px}.scroll,.figure{border-right:1px solid #dbe4e4}}
@media print{body{background:white;font-size:10pt}section,main{padding:6px}section{border:0}header,header p,header .tag{background:white;color:#163543}header>div{padding:12px}nav,.controls{display:none}table{font-size:9px}td,th{padding:5px}tr,h2,.cards{break-inside:avoid}*{print-color-adjust:exact}}
</style></head><body>
<header><div><div class="tag">Perseo &nbsp; / &nbsp; ET183 &nbsp; · &nbsp; 21 dicembre 2026</div><h1>Quanto rendimento resta con un limite alle perdite?</h1>
<p>Tre conti valorizzati in euro, 900 panieri e 108.192 combinazioni. Sui 90 abbinamenti tenuti da parte, tutte le 21 regole ottimizzate fino al limite del 25% lo superano. Scegliere i pesi di minima perdita offre un’alternativa da verificare.</p>
<nav><a href="#scelte">Scelte</a><a href="#simula">Esplora i pesi</a><a href="#anni">Prova annuale</a><a href="#componenti">F7 e concordanza</a><a href="#rischio">Robustezza</a><a href="#metodo">Metodo</a></nav></div></header>
<main><div class="cards">
<div class="card"><b>E0344, massimo libero</b><span class="big">38,37%</span><small>70 / 0 / 30 · senza shock<br>Perdita P90 del 35,95%</small></div>
<div class="card"><b>E0344, minimo rischio</b><span class="big">31,08%</span><small>34 / 38 / 28 · con shock<br>Perdita P90 del 24,56%</small></div>
<div class="card"><b>E0444 con concordanza</b><span class="big">30,51%</span><small>Un terzo per area<br>Perdita P90 del 24,38%</small></div></div>
<section id="scelte"><div class="tag">01 / Pesi fissi · 3 gennaio 2022 – 2 novembre 2026</div><h2>Il compromesso emerso dalla verifica</h2>
<p>I pesi si leggono sempre in ordine <b>USA, Europa, Trade Republic</b>. Le 210 combinazioni di scelta provengono da 630 panieri. Le 90 di verifica abbinano i restanti 270, per replica e quota di ETF disponibili. Il periodo e molti titoli sono comuni. I risultati si riferiscono a simulazioni prima delle imposte.</p>
'''+main+'''
<p class="small">Le colonne a destra della scelta si riferiscono alle 90 composizioni di verifica. P10 è il decimo percentile dei CAGR. Perdita P90 è il novantesimo percentile delle massime cadute da un picco alle aperture comuni. “Entrambi” conta quanti singoli percorsi superano il 30% annuo con una perdita massima entro il 25%. Gli obiettivi della ricerca riguardano la mediana dei rendimenti e il P90 delle perdite dell’insieme.</p>
<div class="note"><b>Il limite conta nel campione di scelta.</b> Sotto il tetto del 25%, E0244 seleziona 43/24/33. La perdita P90 sale dal 24,99% al 27,04% passando alla verifica. Il 23% è irraggiungibile per E0244 ed E0344 con shock. In questi due casi scatta il criterio di minimo rischio già previsto dal piano.</div>
<p>Sui 210 iniziali, la scelta congiunta al 25% era E0344 senza shock con 43/24/33. Nella verifica produce il 33,71% con perdita P90 del 26,31%. Tra i confronti già fissati, E0344 con shock a minima perdita è la combinazione più interessante per tenere insieme le due soglie. Il confronto che l’ha evidenziata è successivo all’apertura delle 90 composizioni.</p>
<p>Con E0344 e protezione da shock, il passaggio dai terzi a 34/38/28 riduce la perdita P90 dal 25,39% al 24,56% e il CAGR mediano dal 31,52% al 31,08%. In 8 casi su 90 la perdita supera comunque il 25%. Il caso peggiore arriva al 33,54%. Il minimo storico di rischio sui 210 è 23,17%, sopra il limite più severo del 23%.</p>
<p>Usando a posteriori tutti i 300 abbinamenti il massimo libero è 38,27% con 78/0/22. Vincolandolo al 25% si ottiene il 33,52% con 46/31/23. In entrambi i casi emerge E0344 senza shock, F7 finale o C. Questi due massimi restano descrittivi.</p></section>
<section id="simula"><div class="tag">02 / Esplora la griglia completa</div><h2>Come cambiano le prestazioni spostando il capitale</h2>
<p>Seleziona una regola e una ripartizione. I cursori modificano le percentuali a passi di un punto. I valori provengono dai risultati salvati, senza richiedere una connessione. Le scelte manuali che tengono conto dei risultati finali hanno solo valore esplorativo.</p>
<div class="controls"><label>Regola di conto<select id="arm">'''+options+'''</select></label>
<label>Ripartizione<select id="which"><option value="1">Minima perdita P90</option><option value="0">Limite del 25%</option><option value="2">Massimo CAGR</option><option value="3">Limite del 24%</option><option value="4">Terzi esatti</option><option value="5">USA e TR al 50%</option><option value="6">Pesi manuali</option></select></label></div>
<div class="controls"><label>USA <output id="ou">34%</output><input type="range" min="0" max="100" step="1" value="34" id="us"></label><label>Europa <output id="oe">38%</output><input type="range" min="0" max="100" step="1" value="38" id="eu"></label></div>
<div class="legend" id="leg">USA 34% · Europa 38% · Trade Republic 28%</div><div id="strip"><span style="background:#154764;width:34%"></span><span style="background:#14917e;width:38%"></span><span style="background:#d09a42;width:28%"></span></div>
<div id="numbers" aria-live="polite"></div><p class="small" id="msg"></p>
<div class="figure"><svg id="plot" viewBox="0 0 890 325" role="img" aria-label="Rendimento mediano e perdita P90 per 5152 ripartizioni sui 90 abbinamenti di verifica"></svg></div>
<p class="small">Ogni punto rappresenta una delle 5.152 ripartizioni per la regola scelta sui 90 abbinamenti. La zona verde corrisponde a CAGR mediano superiore al 30% e perdita P90 entro il 25%. Il cerchio evidenzia i pesi selezionati. Le tabelle del rapporto sono fisse.</p>
<noscript><p>Il grafico interattivo richiede JavaScript. Le tabelle e le conclusioni restano consultabili.</p></noscript></section>
<section id="anni"><div class="tag">03 / Pesi annuali · 2 gennaio 2024 – 2 novembre 2026</div><h2>La scelta annuale ha retto su 34 mesi</h2>
<p>I pesi si scelgono una volta l’anno sulle 210 composizioni iniziali, usando i dati fino alla prima seduta comune di novembre dell’anno precedente. Le quote vengono ripristinate ogni mese. Le misure seguenti riguardano le 90 composizioni di verifica, con capitale e massimo storico continui fra gli anni.</p>
'''+yearly+'''
<p class="small">Le tre coppie di colonne indicano rispettivamente CAGR mediano e perdita P90 con pesi annuali scelti sotto il limite del 25%, con terzi fissi e con pesi annuali liberi. Il confronto usa per ciascuna riga la medesima regola nelle tre aree.</p>
<h3>Da dove arriva il rendimento</h3>'''+ytable+'''
<p class="small">Rendimenti cumulati mediani nel singolo tratto. L’ultima riga copre dieci mesi. La lettera S indica E0344 senza shock. La tabella usa i pesi annuali al limite del 25%. Il costo di ribilanciamento di gennaio ricade nel nuovo anno.</p>
<p>E0244 arriva al 48,08% annuo contro il 45,61% a terzi. Il vantaggio mediano sugli stessi 90 percorsi è +2,37 punti, con un intervallo a blocchi da −4,98 a +12,04 punti. Vince in 61 casi su 90. Fino a gennaio 2026, escludendo gli ultimi dieci mesi, il CAGR mediano era 35,18%. Il 2024 da solo aveva deluso rispetto ai terzi.</p>
<p>Tra le ricomposizioni, E0344 senza shock, F7 finale o C raggiunge il 50,04% con perdita P90 del 23,50%. A terzi la stessa regola produce il 46,33% con perdita P90 del 21,10%. Il guadagno mediano appaiato è di 3,04 punti, con intervallo a blocchi da −4,07 a +11,68 punti. Senza vincolo sui pesi annuali si arriva al 59,68% con una perdita P90 del 30,85%. E0344 con shock e F7 raggiunge il 48,57% con perdita P90 del 23,18%. L’ordinamento fra le strategie usa dati già osservati. Il taglio temporale è rispettato nella scelta dei pesi di ogni strategia. Le regole di partenza erano state sviluppate anche su questi anni.</p>
<div class="note warn"><b>Due periodi diversi.</b> Il confronto 2024–26 esclude il 2022 e il 2023. Il 50,04% non rappresenta una previsione né può essere confrontato direttamente con il 31,08% del periodo completo.</div></section>
<section id="componenti"><div class="tag">04 / F7, concordanza e shock</div><h2>La concordanza può contenere le perdite</h2>
<p>Con terzi identici, su E0444 senza l’ultimo scambio F7, la concordanza riduce il CAGR mediano dal 31,67% al 30,51% e la perdita P90 dal 27,18% al 24,38%. La riduzione della perdita vale 2,80 punti a fronte di 1,16 punti di crescita. Su E0414 standard il CAGR mediano passa dal 30,26% al 28,48% e la perdita P90 dal 28,00% al 24,96%.</p>
<p>Su E0244 a terzi, l’ultimo scambio F7 riduce la mediana dal 31,34% al 31,11%. In 56 su 90 abbinamenti il risultato coincide. Su E0344 a terzi togliere la protezione shock cambia il CAGR mediano di −0,09 punti, anche se il 73,33% delle singole differenze è positivo. Sono due misure distinte.</p>
<p><b>Codici.</b> A indica E0244, B E0444, D E0344 con shock e S E0344 senza shock. Le cifre indicano in ordine l’ultimo scambio F7 e la concordanza, 1 per acceso e 0 per spento. La selezione dei candidati originari resta in tutte le ricomposizioni. C inverte il favorito quando coincidono probabilità di vittoria oltre il 50% e previsione del vantaggio netto positiva. E0414 rimane nel confronto con il selettore standard.</p></section>
<section id="rischio"><div class="tag">05 / Controprove</div><h2>Costi ed esecuzione possono cambiare il verdetto</h2>
'''+stress+'''
<p class="small">CAGR mediano dei 90 abbinamenti in euro. Costo ×2 porta da 15 a 30 punti base per lato, mantenendo un’unità monetaria per ordine. Ritardo di un’apertura. Combinato aggiunge 10 punti base sugli stop oltre a costo e ritardo. ¹ Si tolgono 112 integrazioni di prezzo D2 mantenendo i segnali a monte e le identità delle coppie. La colonna finale conta i casi con peggioramento della perdita massima entro un punto rispetto a UNICA con gli stessi pesi in tutti e quattro gli scenari.</p>
<p>Su E0344 a minimo rischio, a cambio costante e senza spese di trasferimento la mediana è 31,11%. Introducendo il cambio storico sale al 31,28%. Con i trasferimenti scende al 31,08%. Sotto stress combinato resta al 24,34%. Solo 14 abbinamenti su 90 rispettano il precedente criterio di rischio di Perseo.</p>
<h3>Quanto conta la scelta del periodo</h3>
'''+rob+'''
<p class="small">Le prime due colonne numeriche indicano la frequenza con cui sono rispettate entrambe le soglie aggregate. La prima usa 500 rimescolamenti delle aree entro taglia. La seconda usa 4.000 ricampionamenti circolari di blocchi di sei mesi, con gli stessi mesi per tutti. Le ultime due colonne riportano la mediana degli scarti appaiati di CAGR rispetto a UNICA con gli stessi pesi e il relativo intervallo percentile, in punti percentuali.</p>
<p>E0344 a minima perdita supera UNICA in 89 abbinamenti su 90. Gli obiettivi aggregati resistono in 456 rimescolamenti su 500, ma solo in 1.154 simulazioni temporali su 4.000. Queste frequenze descrivono il campione analizzato. Non stimano la probabilità futura di successo. I blocchi ricombinano percorsi già realizzati e costi già applicati, senza riaddestrare i modelli o scegliere nuovamente i pesi.</p></section>
<section id="metodo"><div class="tag">06 / Metodo e decisione</div><h2>Che cosa conservare per la prossima verifica</h2>
<p><b>E0344 con shock a 34/38/28</b> e <b>E0444 con C a terzi</b> sono due confronti per la ricerca sui pesi fissi. Sulla scelta annuale conviene mantenere anche E0244 e l’alternativa a terzi. La selezione fra questi risultati è retrospettiva. Rimangono UNICA come riferimento ed E14 come candidata precedente.</p>
<p>Le 21 regole comprendono 16 ricomposizioni e cinque controlli. Ogni regola è identica nelle tre aree. Il campione contiene 100 repliche stratificate per ciascuna quota di catalogo del 40, 60 e 80%. Repliche 1–70 per scelta e 71–100 per verifica. I cambi giornalieri BCE tramite Frankfurter sono espressi in USD per EUR. Su ciascuna data si usa solo il dato di una data precedente. Gli indici dei conti includono le commissioni interne D2 e lo stato ereditato dal 2020. A ogni ribilanciamento fra conti si applicano altri 30 punti base alla somma degli importi acquistati e venduti. Ipotesi di assenza di costo sull’allocazione iniziale e di liquidazione finale.</p>
<p>Il misto è una simulazione di indici di tre conti con 1.196 date di apertura comuni. Le quotazioni locali avvengono a orari diversi. I cambi di riferimento sono indicativi. L’effettiva accessibilità degli ETF, il prezzo di conversione, le imposte e la disponibilità originaria di tutte le fonti restano da verificare. Molti titoli e tutte le date sono condivisi fra le repliche. Il controllo discreto della perdita alle aperture comuni può sottostimare le perdite infragiornaliere.</p>
<p>Verificati 36.000 conti locali rispetto a ET182, 22.500 confronti di ricostruzione delle quote e 126 decisioni annuali con le serie troncate fisicamente. Tutti i risultati sono storici e simulati.</p></section>
<footer>Perseo · 21 dicembre 2026 &nbsp; · &nbsp; <a href="'''+src+'''">Piano e risultati</a> &nbsp; · &nbsp; <a href="'''+src.replace('/tree/','/blob/')+'''out/congelato.csv">Pesi fissati prima della verifica</a> &nbsp; · &nbsp; <a href="https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.it.html">Cambi BCE</a></footer>
</main><script>
const sets='''+json.dumps(knots)+''',encoded="'''+data+'''";
const a=new Int16Array(Uint8Array.from(atob(encoded),c=>c.charCodeAt(0)).buffer), get=id=>document.getElementById(id);
function val(p,i,k,j){return a[((p*21+i)*5152+k)*4+j]/100}
const pc=n=>n.toFixed(2).replace('.',',')+'%',weights=[];
for(let u=0;u<=100;u++)for(let e=0;e<=100-u;e++)weights.push([u,e,100-u-e]);
weights.push([100/3,100/3,100/3]);
let last=-1,cloud='',X,Y;
function plot(i,k){
 if(last!==i){
  last=i;
  let xx=weights.map((w,r)=>val(1,i,r,2)),yy=weights.map((w,r)=>val(1,i,r,0));
  let l=Math.floor((Math.min(24,...xx)-.2)/5)*5,r=Math.ceil((Math.max(26,...xx)+.2)/5)*5,b=Math.floor((Math.min(29,...yy)-.2)/5)*5,t=Math.ceil((Math.max(31,...yy)+.2)/5)*5;
  X=x=>65+(x-l)*792/(r-l);Y=y=>273-242*(y-b)/(t-b);
  cloud='<rect x="65" y="31" width="792" height="242" fill="#f3f6fa"/><rect x="65" y="31" width="'+(X(25)-65)+'" height="'+(Y(30)-31)+'" fill="#caefe0"/><g fill="#355569" font-size="13"><text x="64" y="18">CAGR mediano</text><text x="857" y="318" text-anchor="end">Perdita massima P90</text>';
  for(let n=l;n<=r;n+=5)cloud+='<path d="M'+X(n)+' 31v242" stroke="'+(n===25?'#14917e':'#d6e0e6')+'"/><text x="'+X(n)+'" y="293" text-anchor="middle">'+n+'%</text>';
  for(let n=b;n<=t;n+=5)cloud+='<path d="M65 '+Y(n)+'h792" stroke="'+(n===30?'#14917e':'#d6e0e6')+'"/><text x="54" y="'+(Y(n)+5)+'" text-anchor="end">'+n+'%</text>';
  cloud+='</g><path fill="none" stroke="#286487" opacity=".52" stroke-width="2.3" stroke-linecap="round" d="'+xx.map((x,r)=>'M'+X(x).toFixed(1)+' '+Y(yy[r]).toFixed(1)+'h.1').join('')+'"/>';
 }
 get('plot').innerHTML=cloud+'<circle cx="'+X(val(1,i,k,2))+'" cy="'+Y(val(1,i,k,0))+'" r="7" stroke="white" stroke-width="2.2" fill="#cf532e"/>';
}
function show(ev){
 let i=+get('arm').value,j=+get('which').value;
 if(ev==='us'||ev==='eu'){j=6;get('which').value='6'}
 let u=+get('us').value,e=+get('eu').value;
 if(u+e>100){if(ev==='eu')u=100-e;else e=100-u}
 const k=j===6?101*u-u*(u-1)/2+e:sets[i][j],w=weights[k],label=w.map(v=>k===5151?'⅓':v+'%');
 get('us').value=Math.round(w[0]);get('eu').value=Math.round(w[1]);get('ou').textContent=label[0];get('oe').textContent=label[1];
 get('leg').textContent=['USA','Europa','Trade Republic'].map((m,n)=>m+' '+label[n]).join(' · ');
 w.forEach((v,n)=>get('strip').children[n].style.width=v+'%');
 get('numbers').innerHTML=['Scelta · 210','Verifica · 90','Insieme · 300'].map((title,p)=>'<div>'+title+'<b>'+pc(val(p,i,k,0))+'</b><small>Perdita P90 '+pc(val(p,i,k,2))+'</small><small>CAGR P10 '+pc(val(p,i,k,1))+'</small><small>Entrambi '+pc(val(p,i,k,3))+'</small></div>').join('');
 let cap=j===0?25:j===3?24:0;
 get('msg').textContent=cap&&val(0,i,k,2)>cap?'Soglia irraggiungibile sui 210. È mostrata la perdita P90 minima.':j===6?'Pesi scelti a mano dopo avere visto i risultati. La verifica diventa esplorativa.':'Il valore grande è il CAGR mediano. Le soglie si valutano sui dati senza arrotondamento.';
 plot(i,k);
}
for (const id of ['arm','which','us','eu'])get(id).addEventListener('input',()=>show(id));
show();
</script></body></html>'''
target=Path(sys.argv[1]) if len(sys.argv)>1 else root/'Perseo_ET183.html'
target.write_text(h,encoding='utf-8')
