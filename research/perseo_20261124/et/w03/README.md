# W03 · Come scegliere il secondo ETF

25 dicembre 2026 · Perseo ETF · Chat «W03 sul ranking ottimizzando la selezione dei primi due ETF». [Piano iniziale](https://github.com/AM1975MA/Test/blob/871ce481a4104ff8fd54f180fa3d4202430d94/research/perseo_20261124/et/w03/PIANO.md) e [integrazione esplorativa](https://github.com/AM1975MA/Test/blob/dbbb0352101e876cd7de6e586740107ddf04a045/research/perseo_20261124/et/w03/INTEGRAZIONE.md).

**Decisione.** Mantenere Ridge con penalità 0,1 e UNICA come riferimento. Nessuna delle tre varianti principali mostra un vantaggio statisticamente confermato. Su TR la variante economica arriva al 25,00% annuo contro il 18,51% di riferimento. Se il 2 settembre 2025 si conserva il secondo ETF di riferimento, il risultato scende al 18,49%. Il miglioramento merita una verifica su date nuove.

## 1. Quale regola ha funzionato nei tre mercati?

I conti ripartono liquidi il 1° aprile 2022. Sono 55 mesi completi fino a ottobre 2026, con ultima valorizzazione all'apertura del 2 novembre. Le celle riportano CAGR e massimo calo dal picco, in quest'ordine. Il calo è espresso come perdita positiva e misurato sulle aperture giornaliere.

| Regola di selezione con UNICA | TR | USA | EU |
|---|---:|---:|---:|
| R · Ridge fisso 0,1 | 18,51% / 31,06% | 13,12% / 18,91% | 16,02% / 14,24% |
| T · Percentile dei due scelti | 17,63% / 31,13% | 1,71% / 32,61% | 13,24% / 19,63% |
| P · Percentile su 12 candidati | 15,81% / 31,15% | −0,81% / 37,66% | 13,24% / 19,63% |
| E · Rendimento netto della coppia gestita | 25,00% / 31,07% | 0,36% / 29,16% | 15,81% / 22,91% |

**R** ristima i coefficienti ogni mese tenendo fissa la penalità. **T** sceglie fra tre penalità in base alla media dei percentili realizzati a 21 sedute dai due strumenti selezionati nelle verifiche interne. **P** considera anche un obiettivo che dà più peso alle prime posizioni e un filtro di correlazione. **E** sceglie fra gli stessi dodici candidati quello con il maggior rendimento logaritmico medio dopo i costi nei conti interni UNICA. Ogni candidato ha il proprio conto progressivo e i propri esiti già maturati. Il conto esterno esegue solo la scelta disponibile al momento del piano.

Il controllo N di W02, ottimizzato sulla correlazione di rango dell'intera graduatoria, ottiene 10,37% TR, 6,04% USA e 10,66% EU. La diagnosi D, che amplia T ai due obiettivi senza filtro, ottiene 15,81%, −1,60% e 13,24%. Nel passaggio da D a P cambia il CAGR solo negli USA.

## 2. Sono migliorati i due ETF selezionati?

Un percentile più alto indica un piazzamento migliore nel catalogo a 21 sedute. Le ultime due colonne contano singole scelte finite nel 10% superiore o nei primi due posti effettivi. Le colonne R ed E si riferiscono agli stessi mesi.

| Mercato | Scelte valutabili per regola | Percentile R / E | Nel primo 10% R / E | Nei primi due R / E |
|---|---:|---:|---:|---:|
| TR | 108 | 61,29 / 60,16 | 44 / 44 | 5 / 5 |
| USA | 110 | 53,46 / 50,61 | 25 / 25 | 13 / 11 |
| EU | 108 | 58,80 / 61,45 | 34 / 38 | 12 / 15 |

Su TR, E conserva il primo ETF tutti i mesi e cambia il secondo 18 volte. La correlazione media delle 18 coppie iniziali è 0,951. Dopo la sostituzione è 0,423. Il percentile medio del secondo scende da 62,62 a 60,30. Le due regole individuano lo stesso numero di ETF fra i primi due effettivi. In EU il piazzamento migliora, mentre il conto con UNICA rende leggermente meno e perde di più dal picco. I due indicatori misurano quindi aspetti diversi della selezione.

A dicembre 2023 le serie rettificate TR ed EU consentono di osservare soltanto 4 e 9 esiti validi per la stima a 21 sedute. Il mese resta nella valutazione economica ed è escluso dalle statistiche sul rango secondo la soglia fissata. Anche giugno 2020 in EU è escluso dalla stima per copertura insufficiente.

## 3. Quanto pesa una sola scelta su TR?

E ha selezionato sempre la penalità 0,1 e il target lineare. Ha preferito il filtro di correlazione da luglio 2023, per 40 piani su 55. La regola parte dal primo classificato e cerca tra i successivi nove il primo con correlazione dei rendimenti giornalieri inferiore a 0,80, calcolata nelle ultime 63 sedute con almeno 45 osservazioni comuni. In mancanza di alternative conserva il secondo iniziale.

**Il 2 settembre 2025** la correlazione della coppia di partenza era 0,997. Quella della nuova coppia era 0,356. I prezzi del ranking si fermavano al 1° settembre, l'ultimo esito di stima al 31 luglio. Il nuovo ETF, acquistato a 5,267 € nella simulazione, è uscito in stop il 24 settembre a 6,673 € ed è rientrato il 30 a 6,428 €. Tutti e tre gli ordini hanno barre nominali osservate. L'acquisto iniziale di 2.411 quote equivale al 26,6% delle 9.048 quote scambiate quel giorno sul mercato di riferimento. Il prezzo realmente ottenibile rimane incerto.

Sostituendo solo la scelta del 2 settembre con quella di R e ripetendo l'intero conto a decisioni successive invariate, il saldo scende da 27.844 € a 21.781 €. Nove delle 18 sostituzioni migliorano il risultato e nove lo peggiorano. Gli effetti non si sommano perché cambiano il capitale, i pesi e gli stop successivi. Annullando i tre migliori differenziali mensili rispetto a R, il vantaggio di E diventa −1,92 punti annui.

## 4. La gestione UNICA amplifica il risultato?

Conti TR da 10.000 €, costi inclusi e imposte personali escluse. Lo scenario combinato raddoppia gli attriti variabili e ritarda l'esecuzione di una seduta. Il tetto di acquisto dell'1% del volume storico resta uno stress separato.

| TR | Riferimento R | Variante E |
|---|---:|---:|
| Capitale finale | 21.799 € | 27.844 € |
| Ordini / stop | 406 / 56 | 373 / 45 |
| Costi cumulati | 2.949 € | 3.825 € |
| CAGR con soli costi maggiorati | 13,66% | 19,02% |
| CAGR con solo ritardo | 19,24% | 24,10% |
| CAGR combinato | 14,36% | 18,08% |
| Calo massimo combinato | 32,04% | 32,04% |
| CAGR con tetto dell'1% | 6,19% | 8,63% |

**Controllo 50/50.** Sulle stesse date, con pesi obiettivo uguali e senza protezioni, R ed E rendono rispettivamente 22,06% e 23,24% su TR, 10,19% e 0,97% negli USA, 23,38% e 25,08% in EU. Il divario TR si riduce da +6,49 a +1,18 punti. Il dimensionamento cambia fra i due motori, quindi la differenza non identifica il contributo di un singolo stop.

**Esecuzione.** La gestione UNICA determina le quantità all'apertura simulata, usa i pesi e le protezioni di W02, stop al 5,5%, ticket di un'unità monetaria, attrito di 15 punti base per lato e 10 aggiuntivi sugli stop. TR usa quote intere, margine d'acquisto del 5%, barre nominali Xetra e dividendi lordi separati. Sette ordini di E e otto di R superano il volume giornaliero registrato. EU e USA usano frazioni su prezzi rettificati e conti da 10.000 euro e 10.000 dollari rispettivamente. Nessuna conversione valutaria. Il 50/50 stima le quantità alla chiusura precedente. La simulazione non certifica eseguiti, spread o disponibilità storica su Trade Republic.

## 5. Quanto è solido il vantaggio?

Differenza di CAGR contro R in punti percentuali con bande simultanee al 95% sui nove confronti principali. Python ricampiona gli stessi mesi per tutte le strategie e i mercati in 50.000 repliche a blocchi circolari di sei mesi. La correzione usa il massimo scarto assoluto standardizzato.

| Mercato | T meno R | P meno R | E meno R |
|---|---:|---:|---:|
| TR | −0,88 [−7,87 / +6,11] | −2,70 [−8,92 / +3,52] | +6,49 [−7,19 / +20,17] |
| USA | −11,41 [−35,94 / +13,13] | −13,93 [−41,38 / +13,52] | −12,76 [−29,93 / +4,41] |
| EU | −2,78 [−14,24 / +8,68] | −2,78 [−14,24 / +8,68] | −0,22 [−12,61 / +12,17] |

Tutte le bande includono zero anche con blocchi di tre e dodici mesi. Per E su TR il valore p unilaterale corretto sui rendimenti logaritmici è 0,339. Wolfram Language ha ricalcolato i rendimenti e le bande con 20.000 repliche. Per E contro R su TR restituisce da −7,04 a +20,03 punti. Il ricampionamento usa i rendimenti dei conti già prodotti. Non ripete l'addestramento né corregge per tutte le ricerche storiche di Perseo.

## 6. Come è stato escluso l'uso del futuro?

**Walk-forward annidato.** Ogni mercato stima il proprio ranking. Il piano della seconda seduta usa le chiusure locali fino alla vigilia. Come in W02 si richiedono l'ultimo prezzo e 100 variazioni valide su 126. Nove variabili in rango descrivono quattro rendimenti, due volatilità, distanza dal massimo, rischio negativo e frequenza dei rialzi. Gli input mancanti in rango sono neutralizzati. Il target di base è il rango del rendimento logaritmico a 21 sedute. Il target alternativo usa la quarta potenza del percentile standardizzata. Le penalità sono 0,1, 0,01 e 1. Ogni mese di stima pesa ugualmente.

Per ogni data, il fit richiede almeno 12 gruppi validi. Servono poi almeno 12 previsioni interne progressive già valutabili. Gli esiti sono ammessi solo se conclusi da almeno cinque sedute sia nel fit interno sia nella scelta esterna. Un singolo esito di validazione mancante riceve 0,5. E usa i rendimenti netti fra due seconde aperture mensili già osservate. Il motore interno si ferma all'ultima apertura ammessa e riparte dall'origine del conto a ogni verifica. Le 6.479 associazioni interne riutilizzano osservazioni pregresse. Le 165 decisioni esterne coprono 55 mesi comuni, non 165 mesi indipendenti.

| Controllo | Esito |
|---|---|
| Separazione minima osservata fra esito e decisione | 17 sedute interne, 18 esterne, 18 economiche |
| Dati troncati alla vigilia | 165 verifiche senza differenze |
| Prezzi futuri alterati | 30 verifiche supplementari senza differenze |
| Conti interni progressivi | 1.980 ricostruzioni con prefissi coerenti |
| Secondo calcolo dei coefficienti e delle correlazioni | 2.472 coppie candidate coincidenti |
| Ingressi delle protezioni | 14 campi per mercato ricalcolati |
| LEAN e Python sui conti R ed E | 2.068 ordini coincidenti in sei conti |

La protezione generale di UNICA considera anche il mercato USA fino al giorno precedente. Le variazioni di apertura di mercato entrano nella protezione dalla seduta successiva. I minimi della giornata servono a simulare l'attivazione dello stop dopo l'apertura. La seconda soluzione dei coefficienti usa minimi quadrati aumentati e condivide le funzioni di costruzione delle variabili. LEAN riceve i piani da Python e verifica esecuzione e contabilità. Scarto massimo giornaliero del saldo inferiore a 0,000001 unità monetarie.

**Limite decisivo.** Nessun uso del futuro è emerso nelle procedure verificate. Non si può escludere che le fonti storiche rettificate abbiano incorporato revisioni successive o che il catalogo ometta ETF cessati. W02 ed ET208 erano già conosciuti, quindi questo storico non costituisce una conferma prospettica indipendente.

## 7. Diagnosi aggiuntiva dopo la prima lettura

In RC il filtro di correlazione è sempre attivo, con penalità fissa 0,1. EL conserva i modelli scelti da E e disattiva il filtro solo al momento della selezione esterna. Il confronto è stato aggiunto dopo aver visto E. Non rientra nelle nove verifiche iniziali.

| CAGR sotto UNICA | TR | USA | EU |
|---|---:|---:|---:|
| R · riferimento | 18,51% | 13,12% | 16,02% |
| E · scelta economica | 25,00% | 0,36% | 15,81% |
| EL · E senza filtro | 18,51% | 3,51% | 11,84% |
| RC · filtro sempre attivo | 28,12% | 17,57% | 15,77% |

Su TR, RC sostituisce il secondo nome in 24 mesi. Il massimo calo è 31,03%, il CAGR combinato 19,45% e quello con tetto dell'1% 7,58%. Dieci ordini superano il volume registrato. Conservando la scelta del riferimento il 2 settembre 2025 scende al 21,45%. Con 50/50 rende il 21,89%, appena sotto R al 22,06%. L'effetto osservato dipende anche dalla gestione UNICA.

La banda simultanea sui tre confronti aggiuntivi per RC meno R su TR è da −3,19 a +22,40 punti con blocchi di sei mesi. Passa da −6,22 a +25,44 con tre mesi e da +1,19 a +18,02 con dodici. La conclusione cambia con la lunghezza dei blocchi. La correzione non assorbe la scelta esplorativa di esaminare RC dopo il test principale.

**Prossima verifica.** Congelare la regola del secondo ETF e misurarla su date nuove insieme al riferimento. Separare effetto della correlazione, variazione dei pesi e rientri dopo stop. Registrare prima dell'ordine segnali e prezzi negoziabili. Nessuna promozione o modifica al portafoglio.
