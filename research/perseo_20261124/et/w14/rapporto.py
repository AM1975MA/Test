from pathlib import Path
import pandas as pd,numpy as np,subprocess,json
B=Path("W14")
df=pd.read_csv(B/'risultati.csv').set_index(['area','modello','scenario'])
def pct(x):return f'{100*x:.2f}%'.replace('.',',')
def num(x):return f'{x:.2f}'.replace('.',',')
names={'AR000':'E0013 fissa','WF_liq':'Solo liquidità','WF':'Scelta completa','AM000':'Senza revisioni','AR100':'Pesi più uniformi','AR010':'Esposizione 80%','AR001':'Stop al 5,5%','LR000':'Soglia 250.000','DR000':'Posizione ridotta','SR000':'Sostituzione fissa','Ridge':'Ridge + UNICA','Q_WF_liq':'Liquidità prudente','Q_AR000':'Fissa prudente','libere':'Vendite integrali'}
def table(codes,sc='stress2',areas=['TR']):
 t='| Strategia | CAGR | Sharpe | Sortino | Calo massimo | Ordini |\n|:--|--:|--:|--:|--:|--:|\n'
 for m in areas:
  for key in codes.split():
   r=df.loc[m,key,sc]
   t+='| '+(m+' · ' if len(areas)>1 else '')+names[key]+f' | {pct(r.CAGR)} | {num(r.Sharpe)} | {num(r.Sortino)} | {pct(r.DD)} | {int(r.ordini)} |\n'
 return t
def scen():
 t='| Scenario TR | E0013 fissa | Solo liquidità | Scelta completa | Liquidità prudente |\n|:--|--:|--:|--:|--:|\n'
 for sc,lab in [('base','Base'),('stress1','Ritardo 1'),('stress2','Ritardo 2'),('estremo','Ritardo 1 e limite 1%'),('stress2_V','Ritardo 2 e volume finale')]:
  t+='| '+lab
  for k in ['AR000','WF_liq','WF','Q_WF_liq']:
   r=df.loc['TR',k,sc];t+=f' | {pct(r.CAGR)} · {num(r.Sharpe)}'
  t+=' |\n'
 return t
body=f"""# W14 · Quanto resta quando gli ordini sono parziali?

**Su TR terrei E0013 con le revisioni. Verificherei a parte la gestione della liquidità.** Se il selettore mensile decide anche pesi, esposizione, stop e revisioni, peggiora il rapporto rendimento/rischio in tutti e tre gli scenari principali su TR. Con due sedute di ritardo, scegliere solo come gestire la liquidità alza lo Sharpe da 1,40 a 1,45. L'intervallo simultaneo della differenza va da −0,86 a +0,96. Il vantaggio resta incerto.

Il principale ostacolo all'esecuzione emerge il **6 febbraio 2025**. Per IE00B77D4428, il 5% della mediana di 725 quote consentiva di comprarne 36 intere. Su Xetra ne risultano scambiate quattro nell'intera seduta. Una variante prudente ne chiede due, ancora metà del volume. Mancano quotazioni denaro e lettera, profondità e conferme di esecuzione su Trade Republic.

## 1 · Il confronto su 10.000 € in TR

Gennaio 2024 – ottobre 2026, 34 mesi, ultima valorizzazione all'apertura del 2 novembre. Ogni cella indica **CAGR e Sharpe**. Costi di simulazione inclusi, imposte escluse. Le righe di stress con uno e due giorni usano gli stessi attriti e la stessa capacità. L'ultima riga applica un vincolo sui volumi osservati a fine giornata ed è solo una sensibilità a posteriori.

{scen()}
Il CAGR dell'85,82% in base proviene dal selettore di liquidità. In 33 mesi su 34 ha scelto la sostituzione. L'unico altro mese è gennaio 2024, in cui ha usato il filtro originale. Applicare sempre la sostituzione rende l'80,22% in base e il 42,97% con due sedute di ritardo. Il divario in base dipende quindi da una sola decisione iniziale e dai suoi effetti successivi sul conto.

## 2 · Quali modifiche aiutano?

Tutte le righe seguenti usano due sedute di ritardo, 30 punti base per lato, 50 in più sulle uscite da stop e il 5% della mediana dei volumi precedenti. Si cambia un solo elemento alla volta rispetto a E0013 fissa, salvo i due selettori e Ridge.

{table('AR000 AM000 LR000 DR000 SR000 AR100 AR010 AR001 WF_liq WF Ridge')}
- **Revisioni.** Su TR i nove aggiornamenti aggiuntivi portano il CAGR dal 33,00% al 38,16% e lo Sharpe da 1,21 a 1,40. Lo Sharpe con revisioni supera quello senza in tutti i 32 abbinamenti a parità di altre regole per ciascuno dei tre scenari principali. I confronti sono correlati e condividono gli stessi nove eventi. In USA ed EU le due varianti coincidono nel periodo. Lasciare al selettore di liquidità anche la scelta delle revisioni non cambia i rendimenti ottenuti.
- **Liquidità.** Su TR, durante le 43 formazioni esterne con revisioni, 14 posizioni non superano il filtro iniziale. Si trova un sostituto per 10. Le altre quattro posizioni restano liquide in quel piano. Aumentare la soglia da 100.000 a 250.000 riduce il rendimento. Il tetto per posizione modifica poco lo Sharpe.
- **Pesi ed esposizione.** Avvicinare i pesi alla parità o ridurre l'esposizione all'80% aiuta di poco lo Sharpe a due sedute, ma lo riduce in base e a una seduta. Lo stop fisso al 5,5% peggiora tutti e tre i confronti TR rispetto alla distanza variabile ET08.
- **Costo ed esposizione.** A due sedute il selettore di liquidità espone in media l'88,6% contro il 75,8% della fissa. I costi fissi e proporzionali cumulati passano da 3.098 a 4.204 €, con lo slittamento sugli stop già nel prezzo. Il calo massimo aumenta in valore assoluto di 5,43 punti. Il calo è una misura descrittiva, senza vincoli nella scelta.

## 3 · Ordini e vendite urgenti

Il controllo W13 con filtro e revisioni è stato replicato su tutte le date e gli ordini dei tre mercati in base, ritardo due e combinato W13. Il CAGR di base TR passa dal 72,93% al 72,84% introducendo esecuzioni parziali. Nello stress a due sedute il conto W14 con vendite integrali rende il 38,48%, contro il 38,16% con vendite limitate. Il combinato W13 limitava solo gli acquisti all'1% e non conservava allo stesso modo i residui.

Con una seduta di ritardo, la fissa lascia un'uscita incompleta su 15 stop e il selettore di liquidità due su 17. Serve una seduta aggiuntiva. Nello stress all'1% il selettore ne lascia sette su 18, con un'attesa massima di due sedute. A due sedute la differenza di rendimento è dovuta all'insieme dei vincoli di negoziazione. Nessuno stop del selettore rimane parziale in quello scenario.

**Verifica aggiunta dopo aver osservato il caso di febbraio.** Ogni acquisto viene limitato anche al 5% del decimo percentile dei volumi delle 20 sedute passate, contando gli zeri. Il selettore mantiene le scelte originali. A due sedute i superamenti del 100% del volume TR scendono da uno a zero e quelli del 10% da sei a tre. In base i superamenti del 10% salgono da nove a dieci. Lo Sharpe a due sedute scende da 1,45 a 1,38. Un tetto sul dato finale riduce il CAGR prudente dal 40,02% al 38,68%. Il vincolo finale può cambiare anche la cassa disponibile per altri acquisti alla stessa apertura. Nessuno dei due test dimostra l'eseguibilità degli ordini.

## 4 · Dipendenza dal periodo e dagli altri mercati

Su TR, con due sedute di ritardo, il vantaggio della gestione di liquidità è concentrato nel 2024. Nel 2025 e nel 2026 parziale il rendimento è inferiore a quello della fissa. Le percentuali sotto sono rendimenti del periodo, senza annualizzazione.

| TR | 2024 | 2025 | Gen–ott 2026 |
|:--|--:|--:|--:|
| E0013 fissa | 20,19% | 47,38% | 41,09% |
| Solo liquidità | 47,53% | 44,74% | 29,50% |

Confronto sugli altri cataloghi, alle stesse condizioni di stress a due sedute. Il capitale iniziale è di 10.000 USD in USA e 10.000 € in EU.

{table('AR000 WF_liq WF','stress2',['USA','EU'])}
I conti USA della fissa e del selettore di liquidità coincidono. In EU il miglioramento dello Sharpe è di circa 0,04. Le 72 bande simultanee sulle differenze rispetto alla fissa comprendono tutte lo zero, incluse 12 uguaglianze esatte negli USA. Sono confronti su percorsi già selezionati. Le bande non correggono tutte le esplorazioni storiche di Perseo.

## 5 · Metodo e decisione

I tre cataloghi sono quelli congelati in W10. Per ogni mercato e ciascuno dei 34 mesi si confrontano 64 configurazioni su tre scenari. La finestra interna cresce da aprile 2022 alla prima apertura del mese precedente, inclusa solo per il patrimonio. Il punteggio è (Sharpe + Sortino / 1,5) / 2. Si sceglie il massimo del peggiore punteggio dei tre scenari. Il fattore 1,5 è una scelta di scala fissata nel piano. La nuova regola entra alla prima formazione del mese mantenendo conto e blocchi. I segnali storici U109/F7 e gli obiettivi W10 sono congelati. L'annidamento riguarda le decisioni W14.

**Controlli.** 1.032 percorsi principali e 144 di sensibilità, 213.938 movimenti simulati, 306 selezioni mensili. Riconciliazione giornaliera di cassa, posizioni, crediti e patrimonio. Bootstrap appaiato con 10.000 repliche di blocchi circolari di 21 sedute, massimo degli scarti standardizzati per mercato e correzione di Bonferroni fra aree. Cataloghi retrospettivi, possibili revisioni dei dati, ammissioni TR incomplete e periodi già esaminati limitano le conclusioni.

**Decisione di ricerca.** Mantenere Ridge 0,1 + UNICA come controllo generale ed E0013 fissa come riferimento di esecuzione. Confrontare su nuove date la fissa e la sola gestione di liquidità con revisioni, registrando per ogni ordine simulato orario, lato, quantità disponibile, spread e residuo. Verificare anche la vendita urgente. Nessuna modifica automatica alla strategia operativa.
"""
(B/'README.md').write_text(body)
html=subprocess.check_output(['pandoc','-f','markdown','-t','html5','--wrap=none'],input=body,text=True)
html=html.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
data={}
for m in ['TR','USA','EU']:
 z=np.load(B/f'{m}_nav.npz')
 d=pd.DatetimeIndex(np.load('W10/maschere_'+m+'.npz')['dates'])
 d=d[d>='2024-01-01']
 data[m]={'date':d.strftime('%Y-%m-%d').tolist()}
 for sc in ['base','stress1','stress2','estremo','consuntivo']:
  data[m][sc]=[]
  for key in ['AR000','WF_liq','WF']:
   v=z[key+'_'+sc];assert len(v)==len(d)
   data[m][sc].append(v.round(2).tolist())
css="""*{box-sizing:border-box}body{margin:0;color:#142e40;background:#f5f6f3;font:17px/1.57 system-ui,sans-serif}main{max-width:980px;margin:auto;background:white;padding:clamp(16px,5vw,62px)}header{color:#04655e;font-size:13px;font-weight:750;letter-spacing:1.6px;border-bottom:2px solid #08786d;padding-bottom:14px}h1{font-size:clamp(29px,4.7vw,47px);letter-spacing:-.04em;line-height:1.08}h2{font-size:25px;line-height:1.2;margin:2.1em 0 .4em;border-top:1px solid #d5e0df;padding-top:1em}strong{color:#094d4c}table{width:100%;border-collapse:collapse;font-size:15px;font-variant-numeric:tabular-nums;white-space:nowrap}td,th{padding:9px 10px;border-bottom:1px solid #d9e2e0}tr:nth-child(even){background:#f2f7f6}th{background:#17384a;color:white}colgroup{display:none}.scroll{overflow:auto}li{margin:10px 0}section{border:1px solid #c5d6d3;border-radius:10px;padding:14px;margin:25px 0}select{font:inherit;font-size:15px;padding:7px;border-radius:6px;border:1px solid #a7bfbc;margin:3px;background:white;color:#0f3342}svg{display:block;width:100%;margin:12px auto}#legend{display:flex;flex-wrap:wrap;justify-content:space-between;font-size:14px;gap:7px;font-weight:650}small{font-size:13px;color:#49626b}a{color:#03685c}input{width:100%;accent-color:#03685c}footer{margin-top:30px;font-size:14px}@media print{body{background:white}main{padding:0}section,tr,h2{break-inside:avoid}h2{break-after:avoid}.scroll{overflow:visible}table{font-size:11px}input{display:none}}"""
panel="""<section><b>Patrimonio simulato</b> <select aria-label="Mercato" id="area"><option>TR</option><option>USA</option><option>EU</option></select><select id="sc" aria-label="Scenario"><option value="stress2">Stress +2 sedute</option><option value="stress1">Stress +1 seduta</option><option value="base">Base</option><option value="estremo">Stress 1%</option><option value="consuntivo">+2 con volume finale</option></select><svg id="plot" viewBox="0 0 760 310" role="img" aria-label="Confronto dei tre patrimoni nel periodo"></svg><input id="pos" aria-label="Data" type="range" min="0"><div id="legend"></div><small>Sposta il cursore per leggere i saldi alla data scelta. Il testo e le tabelle sotto riportano i confronti indicati nei titoli.</small></section>"""
js="""const data=DATA, el=id=>document.getElementById(id), colors=['#395ca3','#008575','#b24b20'], labels=['Fissa','Solo liquidità','Completa'];
function draw(reset){
const m=el('area').value,D=data[m],v=D[el('sc').value],n=D.date.length,s=el('pos');s.max=n-1;if(reset)s.value=n-1;
let i=+s.value,top=Math.ceil(Math.max(...v.flat())/5000)*5000,x=j=>76+665*j/(n-1),y=t=>273-253*t/top,fmt=t=>Math.round(t).toLocaleString('it-IT'),out='';
for(let j=0;j<=4;j++){let t=top*j/4;out+='<path d="M76 '+y(t)+'H741" stroke="#d7e3df"/><text x="66" y="'+(y(t)+5)+'" text-anchor="end">'+fmt(t)+'</text>'}
for(let j=0;j<n;j++){if(!j||D.date[j].slice(0,4)!=D.date[j-1].slice(0,4))out+='<text x="'+x(j)+'" y="299">'+D.date[j].slice(0,4)+'</text>'}
out+='<path d="M'+x(i)+' 13V274" stroke="#648085" stroke-dasharray="4 4"/>';
v.forEach((a,k)=>{out+='<path stroke="'+colors[k]+'" fill="none" stroke-width="2.3" d="'+a.map((t,j)=>(j?'L':'M')+x(j).toFixed(2)+' '+y(t).toFixed(2)).join('')+'"/><circle cx="'+x(i)+'" cy="'+y(a[i])+'" r="4" fill="'+colors[k]+'"/>'});
el('plot').innerHTML='<g font-size="17" fill="#435a63">'+out+'</g>';el('legend').innerHTML=D.date[i].split('-').reverse().join('/')+v.map((a,k)=>'<span style="color:'+colors[k]+'">'+labels[k]+' '+fmt(a[i])+(m=='USA'?' $':' €')+'</span>').join('')}
el('area').onchange=()=>draw(true);el('sc').onchange=el('pos').oninput=()=>draw(false);draw(true)"""
html=html.replace('</h1>','</h1>',1).replace('<h2 ',panel+'<h2 ',1)
Path('Perseo_W14.html').write_text('<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · W14</title><style>'+css+'</style><main><header>PERSEO ETF　/　W14　·　27 DIC 2026</header>'+html+'<footer><a href="https://github.com/AM1975MA/Test/blob/6691bf57d070e8a62ff9cb4c82eed89e55aafdec/research/perseo_20261124/et/w14/PIANO.md">Piano iniziale</a> · <a href="https://github.com/AM1975MA/Test/blob/465e737328109f1e428fb66e7e4ada80307e90ea/research/perseo_20261124/et/w14/SUPPLEMENTO.md">Verifica aggiuntiva</a></footer></main><script>'+js.replace('DATA',json.dumps(data,separators=(',',':')) )+'</script></html>')
