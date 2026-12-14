from pathlib import Path
import pandas as pd
import numpy as np
W=Path(__file__).resolve().parents[1]
def read(n):return pd.read_csv(W/'results'/n,float_precision='round_trip')
def pc(x,delta=False,n=2):
    if pd.isna(x):return '—'
    if abs(x*100)<0.5*10**(-n): x=0.
    return format(100*x,('+' if delta and x else '')+'.'+str(n)+'f').replace('.',',').replace('-','−')+('' if delta else '%')
def pp(x):return pc(x,True)
def tbl(head,rows,left=1):
    rows=[head,['---']*left+['---:']*(len(head)-left)]+list(rows)
    assert all(len(r)==len(head) for r in rows)
    return '\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)
mkt=['USA','EU','TR'];names=['USA','Europa','Trade Republic']
c=pd.concat([read('conti.csv'),read('conti_R.csv')]).query("version=='D2' and scenario=='base'").set_index(['rule','market'])
a=read('annuali.csv').query("version=='D2' and scenario=='base'").set_index(['rule','market','year'])['return']
def value(r,m):return c.loc[(r,m),'cagr']
def table(pairs,ref):
    return tbl(['Configurazione']+names,([l]+[(pc(value(r,m)) if not ref else pp(value(r,m)-value(ref,m))) for m in mkt] for r,l in pairs))
base=table([('UNICA','UNICA'),('F8','Freno ET08'),('E14','ET14-E con Freno · totale'),('Moto','**Residua del moto**'),('Innovazione','Errore del moto previsto'),('Mercato','Residua del benchmark'),('Coda','Quantile individuale'),('Esiti','Limiti dagli esiti del ticker')],None)
eff=table([('Minimo','Solo minimo'),('Massimo','Solo massimo'),('Limiti','Entrambi i limiti'),('Scala','Solo moltiplicatore'),('Coda','Tutti e tre · Coda'),('Paniere','Fattore mediano di mercato'),('Esiti','Limiti da esiti passati'),('Attesa','Attesa se ancora debole'),('Sempre','Attesa se manca conferma'),('CodaAttesa','Coda + attesa se debole'),('EsitiAttesa','Esiti + attesa se debole')],'E14')
vol=table([('Moto','Moto'),('Innovazione','Innovazione'),('Mercato','Mercato'),('MotoCoda','Moto + Coda'),('InnovazioneCoda','Innovazione + Coda'),('MercatoCoda','Mercato + Coda')],'E14')
annual=tbl(['Anno']+names,([str(y)+('¹' if y==2026 else '')]+[' → '.join(pc(a[r,m,y]) for r in ('E14','Moto')) for m in mkt] for y in range(2022,2027)))
q=read('previsione.csv').query("ticker=='*' and group=='detenuti'").set_index(['measure','market'])
quality=tbl(['Errore sul 99° percentile']+names,([l]+[pc(q.loc[(r,m),'loss']/q.loc[('Totale',m),'loss']-1,True)+'%' for m in mkt] for r,l in [('Moto','Moto'),('Innovazione','Innovazione'),('Mercato','Mercato'),('Coda','Coda')]))
z=read('effetti.csv').query("rule=='Moto'").sort_values('date')
impact=tbl(['Data','ETF','Totale','Moto','Δ saldo a 5 sedute, pp'],([r.date,r.ticker,pc(r.dist,False,3),pc(r.trial,False,3),pc(r.nav_5,True,3)] for r in z.itertuples()),2)
p=read('posizioni.csv.gz');t=read('ticker.csv');scores=read('previsione.csv').query("group=='detenuti' and measure=='Moto'").set_index(['market','ticker'])
rows=[]
for r in t.itertuples():
    b=p[(p.market==r.market)&(p.ticker==r.ticker)&p.active]
    key=(r.market,r.ticker)
    s=scores.loc[key,'explained'] if key in scores.index else np.nan
    row={'Paniere':r.market,'ETF':r.ticker,'Sedute in posizione':r.held,'Sedute con stop adattivo':len(b),
          'Sedute con quantile stimabile':b.q99.notna().sum(),'Varianza spiegata dal moto (%)':100*s}
    for k,l in [('sigma','Volatilità totale'),('moto','Volatilità residua del moto'),('d_E14','Stop di riferimento'),('d_Moto','Stop Moto'),
               ('floor','Minimo Coda'),('ceiling','Massimo Coda'),('d_Coda','Stop Coda'),('economic_floor','Minimo Esiti'),
               ('economic_ceiling','Massimo Esiti'),('d_Esiti','Stop Esiti')]:
        row[l+' medio (%)' if l not in ['Volatilità totale','Volatilità residua del moto'] else l+' media (%)']=100*b[k].mean()
    for k in ['Moto','Coda','Esiti','Mercato','Innovazione']:
        row['Eseguiti diversi '+k]=b['change_'+k].sum()
    rows.append(row)
df=pd.DataFrame(rows)
assert len(df)==174 and df['Sedute con stop adattivo'].sum()==6236
df.to_csv(W/'Perseo_ET15_per_ETF.csv',sep=';',decimal=',',float_format='%.5f',index=False,encoding='utf-8-sig')
samples=tbl(['ETF','Sedute','Totale','Moto','Coda','Esiti'],([t,int(b.iloc[0,3])]+[pc(b.iloc[0,i]/100) for i in [8,9,12,15]] for t in ['UNG','XSD','IBCJ.DE','IE00BQQP9G91'] for b in [df[df.ETF==t]]),1)
report=f"""# Perseo ETF | La volatilità che conta per lo stop

**ET15, ET15-R, ET16 ed ET17** · 14 dicembre 2026 · Studio retrospettivo sui tre panieri

## Decisione

**Mantenere UNICA come riferimento ufficiale e ET14-E con Freno come candidata di ricerca.** Tenere la volatilità residua del moto sotto osservazione. Conservare le regole attuali per il riacquisto. Le prove sui limiti personalizzati non giustificano una sostituzione comune ai tre mercati.

Nelle prove precedenti la volatilità comprendeva le variazioni di velocità del ticker e il movimento del mercato. La deviazione standard dei rendimenti logaritmici sottrae già il rendimento medio della finestra. Un moto a velocità costante nel log prezzo, da solo, ha volatilità nulla. La domanda utile è quanto si guadagna separando anche la parte del moto che accelera o rallenta.

### Rendimento annuo composto simulato

{base}

Dal 3 gennaio 2022 all'apertura del 2 novembre 2026, 58 mesi completi. Valutazione su D2, stato del conto dal 2020, USD per gli USA ed EUR per gli altri due panieri. I rendimenti sono dopo i costi simulati e prima delle imposte. Le differenze sono calcolate prima dell'arrotondamento. E14 indica sempre ET14-E con Freno ET08.

## 1. La volatilità totale e la quota spiegata dal moto

Per ciascuna apertura si usano i dati fino alla chiusura precedente. La volatilità totale è la deviazione standard dei rendimenti logaritmici giornalieri del titolo nelle precedenti 63 sedute, con almeno 50 osservazioni. La misura ordinaria calcola tre volte questa volatilità e limita la distanza fra 5,5% e 12%. In allerta di mercato o quando interviene Freno rimane il 5,5% fisso.

| Misura | Cosa si sottrae al rendimento | Cosa verifica |
|---|---|---|
| Totale | La media dei rendimenti nella finestra | Dispersione che include il moto variabile e il mercato |
| Moto | Una retta stimata sui rendimenti nel tempo, equivalente a velocità e accelerazione del log prezzo | Dispersione attorno al percorso già osservato |
| Innovazione | La pendenza dei 21 log prezzi **precedenti** a ciascun rendimento | Quanto sorprende il rendimento rispetto al moto prevedibile quel giorno |
| Mercato | Intercetta e contributo lineare del benchmark del conto | Componente specifica rispetto a SPY, EXSA.DE o IE00B5BMR087 |

Nella variante Moto, per i giorni passati s si stima **rₛ = α + βs + εₛ**. La misura di rumore è **√(Σ εₛ² / (n−1))**. Si mantiene il denominatore della misura totale per isolare la quota spiegata. Il controllo con denominatore n−2 corregge per i due parametri stimati. Innovazione misura errori di previsione realmente disponibili a posteriori per ogni giorno passato. Una buona descrizione del passato può essere una cattiva previsione.

**Quota di varianza spiegata dal moto** sulle osservazioni valide con posizione aperta e distanza adattiva, media dei rapporti giornalieri.

| Paniere | Posizioni-giorno | Moto | Benchmark | Stop al minimo¹ | Stop al massimo¹ |
|---|---:|---:|---:|---:|---:|
| USA | 1.933 | 1,59% | 43,26% | 996 / 1.933 | 93 / 1.933 |
| Europa | 2.207 | 1,29% | 48,79% | 1.740 / 2.226 | 0 / 2.226 |
| Trade Republic | 2.059 | 1,50% | 33,61% | 1.286 / 2.077 | 29 / 2.077 |

¹ Per i limiti si contano tutte le posizioni adattive, anche quelle prive di un minimo verificato per valutare la previsione. La quota spiegata dal moto riguarda solo questa specificazione lineare dei rendimenti. Le due regressioni sono separate e le rispettive quote non si sommano.

### Che cosa cambia a parità di regole

Δ CAGR in punti percentuali (pp) rispetto a E14. La seconda metà della tabella applica anche la personalizzazione del quantile descritta più avanti.

{vol}

Il segnale Moto aumenta il CAGR di 0,21 pp negli USA e 0,08 pp su Trade Republic. In Europa coincide con il controllo. Nei tre conti conserva le stesse date, gli stessi strumenti e il verso di tutti gli ordini. La differenza iniziale proviene dal prezzo simulato di otto stop, poi si propaga sul capitale. Restano 930 ordini e 60 stop. Il calo massimo passa da −26,25% a −26,23% su TR e resta pressoché identico negli altri due panieri.

### Gli otto eseguiti che spiegano la differenza

Le due colonne centrali riportano la distanza dalla chiusura precedente. L'ultima colonna cambia solo quella singola distanza per un giorno e segue il conto per cinque aperture, con identico stato iniziale. Gli effetti isolati non si possono sommare.

{impact}

Per XSD il 12 maggio 2026 la soglia è passata da circa 7,92% a 7,25%. Ripetere solo tale modifica aggiunge 0,175 pp al CAGR statunitense, rispetto ai 0,209 pp della regola completa. Sette delle otto differenze cadono nel 2026. La rarità lascia incerta la generalizzazione. L'argomento decisivo è che le vendite restano le stesse e l'accuratezza sulle escursioni future non migliora.

### Anno per anno, E14 → Moto

{annual}

¹ Il 2026 comprende dieci mesi fino all'apertura del 2 novembre. Le differenze minime possono scomparire nell'arrotondamento.

### La misura prevede meglio il rischio di discesa?

Per ogni posizione adattiva con dati osservati confronto il ribasso dalla chiusura precedente fino al minimo della seduta con la previsione del 99° percentile, prima di applicare i limiti allo stop. Uso la perdita quantilica, che pesa 0,99 lo scarto quando il ribasso supera la previsione e 0,01 quando è minore. È una diagnosi del rischio, distinta dal rendimento del conto. Nella tabella una variazione negativa dell'errore è favorevole.

{quality}

Il vantaggio di prezzo di Moto convive con una lieve crescita dell'errore. Rimuovere il benchmark sottostima una componente che continua a incidere sul prezzo assoluto. Con Mercato gli USA guadagnano 3,46 pp di CAGR, ma aumentano gli stop in tutti i panieri e il rendimento peggiora in Europa e TR.

## 2. ET15 | Quanto deve dipendere dal ticker la distanza ottimale?

La misura di partenza è già specifica del titolo. Ho reso variabili anche i due limiti e il coefficiente che moltiplica la volatilità. I parametri sono identici per i tre mercati. Nessun parametro è scelto cercando il miglior CAGR del singolo ETF.

**Coda** calcola ogni giorno passato la perdita fino al minimo, divisa per la volatilità stimata alla vigilia di quel giorno. Sulle 504 sedute precedenti si stima il 99° percentile Q, con almeno 126 dati validi. Il fattore del titolo è **a = (252 + n Q / 3) / (252 + n)**, limitato tra 4/5,5 e 15/12. Se manca storia vale 1. Il fattore moltiplica la scala 3 e i limiti del 5,5% e 12%. Le prove parziali cambiano una sola componente.

**Esiti** modifica separatamente il minimo verso il 4% e il massimo verso il 15% soltanto se il confronto storico del titolo è favorevole. Usa le occasioni in cui sarebbe cambiata una vendita o il prezzo. Confronta il ricavo dello stop al netto dei costi proporzionali di uscita e ricostituzione con il prezzo alla quinta apertura successiva. Distanza minima fra osservazioni di cinque sedute per lato. Un esito diventa utilizzabile da s+6. La formula restringe la modifica quando ci sono pochi dati o segnali discordanti. Il conto completo conserva i costi fissi e il rientro nativo.

### Esempi di distanze medie per ETF

Solo sedute con posizione effettiva di E14 prima dello stop e con formula adattiva attiva. Le percentuali rappresentano distanze medie storiche, senza valore di segnale corrente.

{samples}

Il CSV per ETF copre 174 combinazioni paniere–strumento. Di queste, 143 sono state detenute e 141 hanno avuto almeno una seduta in posizione con la formula adattiva. Le celle vuote identificano l'assenza di una misura confrontabile.

### Scomposizione e interazioni ET17

Ogni numero è la variazione del CAGR in pp rispetto a E14. Le due righe di attesa isolano il rientro e le ultime due ne verificano l'interazione con la distanza.

{eff}

Il solo massimo personalizzato modifica un unico eseguito fra le posizioni di E14, su UNG il 13 gennaio 2022. In Europa il limite del 12% non vincola mai le distanze ordinarie in posizione. Il metodo Esiti modifica sei eseguiti complessivi, due per mercato. La modifica congiunta di Coda cambia 23 eseguiti, con sette stop evitati, due aggiunti e quattordici prezzi diversi. Gli esiti non sostengono una sostituzione generalizzata.

## 3. ET16 | Aspettare ancora dopo lo stop?

SHOCK_DEPTH consente il recupero da +2 sedute, con scadenza ordinaria a +4. Per una perdita eseguita almeno dell'8% usa +4 e +7. La variante Attesa rinvia di una seduta la scadenza automatica quando l'ultima chiusura nota è ancora pari o inferiore al prezzo grezzo di vendita. Conserva i rientri confermati.

Fra 60 stop, 57 sono osservabili fino alla decisione di sblocco. Tre stop del 30 ottobre 2026 sono censurati. In 31 casi la condizione di debolezza ricorre alla scadenza e in 25 determina un acquisto immediato nel controllo. Per questi 25 casi abbiamo simulato il singolo rinvio a parità di stato.

| Conto | Rinvii isolati | Saldo a 5 sedute migliore | Δ medio minimo a 5 | Δ medio saldo a 5 | Δ medio al prossimo piano |
|---|---:|---:|---:|---:|---:|
| USA | 11 | 4 | −0,13 pp | −0,20 pp | −0,23 pp |
| Europa | 4 | 2 | +0,24 pp | +0,50 pp | +0,52 pp |
| Trade Republic | 10 | 1 | −0,65 pp | −2,50 pp | −2,66 pp |

A parità di 23 episodi con riacquisto osservabile in entrambi i percorsi, i nuovi stop nelle cinque sedute dal riacquisto scendono da sette a quattro. In altri due casi il rinvio ha eliminato del tutto il riacquisto nel periodo osservato. Nel complesso l'attesa perde 1,01 pp di saldo medio a cinque aperture sui 25 casi. Il minor numero di ricadute non compensa i rimbalzi persi.

### Uno stesso ETF mostra entrambi i rischi

Su TR, IE00BQQP9G91 ha avuto due decisioni strettamente legate.

- **27 gennaio 2026.** Il limite effettivo del controllo era 7,86%. Coda lo avrebbe portato al 9,03%, evitando lo stop. Cambiando solo questa distanza il saldo dopo cinque sedute scende di 14,37 pp sul patrimonio del conto.
- **2 febbraio 2026.** Dopo l'uscita ordinaria il conto ricompra il titolo. Il calo fino al minimo è 8,941% contro una barriera del 9,008%, uno scarto di appena 6,7 punti base. Un giorno di attesa fa perdere 9,95 pp di saldo relativo a cinque sedute. Il titolo viene sospeso dal piano il giorno successivo.
- **Controllo di sensibilità.** Stringere di 10 punti base le distanze adattive di E14 rispettando i limiti aggiunge uno stop il 2 febbraio e porta il CAGR TR da 54,44% a 51,36%. I tre confronti hanno ipotesi distinte e finestre sovrapposte.

## 4. Robustezza, limiti e seguito

- **Stress di esecuzione.** Con costi ordinari, raddoppio della parte variabile, un giorno di ritardo e stress congiunto, il vantaggio minimo di Moto su E14 nella griglia D2 è +0,19 pp negli USA, zero in Europa e +0,075 pp su TR. Il segno resta coerente sulle griglie precedente e prudente. Queste prove condividono lo storico.
- **Controlli successivi.** Con il denominatore n−2 il vantaggio in base scende a +0,15 pp negli USA e +0,05 su TR. Una piccola contrazione uniforme senza stima del moto causa invece uno stop in più su TR. Spostando le due barriere insieme di ±5 e ±10 punti base e provando l'arrotondamento al decimo di punto, Moto conserva uno scarto positivo in USA e TR e nullo in Europa. I livelli assoluti restano sensibili.
- **Concentrazione.** Eliminando dalla somma logaritmica i tre mesi più favorevoli a Moto, il guadagno relativo cumulato residuo è inferiore a 0,001 punti log negli USA e circa 0,02 su TR. Le differenze annualizzate logaritmiche contro E14 hanno intervalli simultanei esplorativi al 95% da −0,26 a +0,52 punti negli USA e da −0,07 a +0,18 su TR. Europa identica. Ricampionamento circolare sincronizzato su 58 mesi, 12.000 repliche, blocchi di sei mesi con sensibilità a tre e dodici. Le famiglie principale e residua sono separate.
- **Decisione.** Alcuni conti superano lo schermo economico rispetto a UNICA soprattutto grazie a ET14-E e Freno. Il contributo aggiuntivo della sola volatilità residua non è ancora dimostrato. I test su Moto sono stati fissati dopo le prime prove totali. Le verifiche sui gradi di libertà e sulle perturbazioni sono successive.
- **Prossima osservazione utile.** Conservare totale e Moto in parallelo su dati mai usati, registrando separatamente i casi in cui cambia il prezzo e quelli in cui cambia la vendita. Dare priorità ai riacquisti con apertura vicina alla barriera. Verificare quotazioni, sequenza intragiornaliera, spread ed eseguibilità senza riottimizzare la soglia sul caso del 2 febbraio. V01 fermo, nessun ordine reale.

### Tracciabilità

660 percorsi di strategia, 75 percorsi di controllo aggiuntivi, 144 confronti con l'archivio precedente su 70.880 ordini, 150 troncamenti di percorso a due date e 273 regressioni ricalcolate direttamente. Il controllo dei 735 percorsi ricostruisce 339.484 eseguiti simulati, inclusi periodo iniziale e ripetizioni, con errore assoluto massimo sul conto inferiore a 0,000000001. Le due esecuzioni hanno prodotto risultati identici.

Il calcolo usa quote frazionarie, liquidità infruttifera e 15 punti base per lato più 1 per ordine. Lo scenario combinato usa 30 punti base per lato, una seduta di ritardo e ulteriori 10 punti base sugli stop. I prezzi di attivazione e riempimento sono approssimati con apertura e minimo giornaliero. Le prove di causalità riguardano il flusso di calcolo sugli archivi forniti. Restano da certificare storia di negoziabilità, date di disponibilità e qualità dei dati. I rendimenti simulati non sono previsioni.

Le fonti numeriche sono i dati e i registri del progetto contenuti nel pacchetto. Per il metodo si vedano [Hyndman e Athanasopoulos sulla validazione temporale](https://otexts.com/fpptr/tscv.html), [CFA Institute su simulazione e limiti dei backtest](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/backtesting-and-simulation) e [Investor.gov sull'esecuzione degli stop](https://www.investor.gov/introduction-investing/investing-basics/glossary/stop-order).
"""
(W/'Perseo_ET15_ET17.md').write_text(report,encoding='utf-8')
