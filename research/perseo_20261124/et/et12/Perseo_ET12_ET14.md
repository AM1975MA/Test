# Perseo ETF | Come migliorare la protezione dei profitti

**ET12, ET13, ET14 ed estensione esplorativa ET14-E** · 14 dicembre 2026  
Ricerca su tre conti simulati dal 3 gennaio 2022 all’apertura del 2 novembre 2026.

**Decisione.** Tenere UNICA come riferimento. Conservare il 75/25 originario. Fissare per la verifica su dati nuovi una sola configurazione, le tre correzioni di TRAIL_PROFIT con Freno ET08. Il rischio da sorvegliare è il rientro troppo presto dopo uno stop. Nessun cambiamento a V01.

**La scoperta più utile riguarda il momento della decisione.** In tre delle dodici sospensioni la condizione che aveva fatto scattare il segnale era già rientrata alla revisione. A volte vendere quel giorno è costato molto. Una volta, invece, attendere ha evitato di ricomprare troppo presto. La distinzione emerge dagli ordini effettivamente simulati.

## Risultato economico e attribuzione

Crescita annua composta (CAGR) al netto dei costi simulati, prima delle imposte. Le differenze in punti percentuali (pp) si calcolano prima di arrotondare.

| Configurazione | USA | Europa | Trade Republic |
| --- | ---: | ---: | ---: |
| UNICA | 50,30% | 24,36% | 43,69% |
| ET07 · stop adattivo | 52,57% | 24,61% | 52,76% |
| Freno ET08, incluso ET07 | 53,73% | 24,61% | 54,44% |
| Tre correzioni su UNICA | 53,26% | 24,91% | 43,69% |
| **Tre correzioni con Freno** | 56,87% | 25,16% | 54,44% |
| Δ totale su UNICA, pp | +6,57 | +0,80 | +10,76 |
| Δ delle correzioni su Freno, pp | +3,14 | +0,55 | 0,00 |

Su Trade Republic tutto il vantaggio rispetto a UNICA era già presente con Freno. Lo stop adattivo di ET07 spiega 9,08 pp dei 10,76 totali e il filtro Freno aggiunge 1,68 pp. In Europa ET07 e Freno coincidono sul calendario storico. I tre conti restano separati.

## 1. ET12 | Quando una sospensione aiuta

TRAIL_PROFIT registra la chiusura precedente all'ingresso del titolo nel piano e il massimo successivo. La fascia di attivazione vale due volte la volatilità giornaliera dei rendimenti logaritmici per √5, con finestra di 21 sedute, almeno 18 osservazioni e limiti 8–18%. Il massimo deve aver superato o raggiunto l'ingresso maggiorato della fascia. Il segnale scatta quando l'ultima chiusura è sotto il massimo ridotto della fascia. Normalmente il conto aggiorna lo stato ogni cinque sedute o al cambio della coppia.

Per ciascuna sospensione si riparte dallo stesso patrimonio, con le stesse posizioni e gli stessi blocchi. Il confronto spegne solo quella sospensione per la sua durata originale e lascia evolvere il conto con i costi e gli stop ordinari. **Un valore positivo indica un vantaggio della protezione ordinaria.** Il minimo comprende l'apertura iniziale e le cinque successive. Misura il peggior saldo rispetto al punto di partenza, senza ricostruire l'escursione intragiornaliera. Il saldo al piano usa l'apertura del prossimo aggiornamento, anche intermedio su TR.

| Revisione | ETF | Attesa | Valido | Vendita | Δ minimo 5 | Δ saldo 5 | Δ al piano |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2022-01-25 | UNG | 2 | no | sì | 0,00 | −6,82 | −7,61 |
| 2022-06-22 | EXH1.DE | 3 | sì | sì | +0,73 | −1,45 | −0,12 |
| 2022-06-27 | USL | 4 | sì | sì | +0,69 | +0,69 | +0,69 |
| 2022-08-30 | XRT | 1 | sì | sì | +1,13 | +1,13 | +1,08 |
| 2022-08-31 | EXV9.DE | 1 | sì | sì | +0,38 | +0,39 | +0,37 |
| 2024-01-08 | XSD | 1 | no | sì | 0,00 | −0,71 | −4,00 |
| 2024-06-12 | IBCJ.DE | 0 | sì | sì | +0,19 | −1,26 | −4,79 |
| 2024-07-23 | XSD | 1 | no | no | +3,40 | +3,14 | +5,96 |
| 2024-11-13 | PALL | 4 | sì | sì | −0,87 | −7,52 | −3,36 |
| 2025-09-01 | IBCJ.DE | 0 | sì | sì | +0,97 | +0,18 | +0,57 |
| 2025-10-30 | GLD | 0 | sì | sì | −0,19 | −0,11 | −0,19 |
| 2026-02-03 | IE00BQQP9G91 | 0 | sì | no | +1,67 | +1,67 | +1,67 |

Le differenze sono in pp sul patrimonio iniziale dell'episodio. Attesa in sedute dal primo segnale utilizzabile. “Valido” indica che la violazione persiste alla revisione. “Vendita” indica una vendita di ribilanciamento del titolo sospeso quel giorno. UNG, USL, XRT, XSD, PALL e GLD appartengono agli USA. I codici .DE appartengono all'Europa e l'ISIN finale a Trade Republic.

- **12 sospensioni, 10 vendite, 8 decisioni differite.** In 8 episodi il minimo migliora, in 2 peggiora e in 2 resta uguale. Protezione media del minimo **+0,68 pp**. Al quinto giorno il saldo medio è **−0,89 pp** e quello mediano **+0,03 pp**. Al prossimo piano la media è **−0,81 pp**. Gli episodi hanno uguale peso e i loro effetti non sono sommabili.
- **Scomposizione del saldo a cinque sedute.** Tenendo l'altro titolo al peso di piano, sospendere il primo costa in media 0,79 pp. Portare l'altro al 50% costa altri 0,10 pp. Le componenti includono le conseguenze sugli ordini, con questa sequenza di confronto.
- **UNG, 25 gennaio 2022.** La flessione dal massimo era scesa dal 19,66% al 16,59%, sotto la soglia del 18%. L'uscita ha rinunciato a 6,82 pp in cinque sedute e 7,61 pp fino al piano successivo.
- **IBCJ.DE, giugno 2024.** Il recupero era utilizzabile il 20 giugno. Il piano lo ha recepito il 26. Anticipare solo la riattivazione vale +1,54 pp fino al 26 e +1,70 pp fino al piano successivo. Su quattro recuperi, tre hanno atteso la revisione. Negli altri otto casi il titolo ha lasciato la coppia.
- **Trade Republic, 3 febbraio 2026.** UNICA aveva già venduto IE00BQQP9G91. I +1,67 pp a cinque sedute derivano interamente dal passaggio di IE0003Z9E2Y3 dal 75% al 50%. Con Freno il titolo era ancora in conto e la vendita avviene davvero. La protezione del minimo sale a +3,97 pp e il saldo a cinque sedute è −0,01 pp.

### Cosa cambia applicando ciascuna correzione da sola

Δ CAGR in pp su UNICA con lo stesso stop fisso. Solo la prima riga è l'ipotesi primaria ET12.

| Configurazione | USA | Europa | Trade Republic |
| --- | ---: | ---: | ---: |
| **Conferma alla revisione** | +2,36 | 0,00 | 0,00 |
| Rientro alla prima apertura utile | +0,05 | +0,43 | 0,00 |
| Altro ETF al minore fra piano e 50% | +0,69 | +0,11 | 0,00 |
| Altro ETF sempre al peso di piano | +1,28 | +0,22 | −0,52 |
| Durata massima di cinque sedute | −2,13 | +0,64 | 0,00 |
| Uscita alla prima apertura utile | +1,83 | +0,50 | 0,00 |
| Disattivazione dal 2022 | +1,17 | +1,26 | −0,52 |

La conferma migliora gli USA anche con costi maggiorati, ritardo e stress congiunto. Nessuna violazione da annullare in Europa e TR sul calendario originario. Disattivare TRAIL_PROFIT dal 2022 conserva lo stato iniziale ereditato. La prova ET11 lo spegneva già dal 2020, da cui una piccola differenza per l'Europa.

## 2. ET13 | Il filtro sul peso del favorito

Quando il piano assegna 75/25, il favorito deve prevalere in almeno 8 dei 12 blocchi disgiunti di cinque sedute precedenti. In caso contrario Stabile porta la divisione a due terzi e un terzo. Se mancano le 13 chiusure di confine per entrambi, restano i pesi esistenti. La graduatoria non cambia.

**Escludere questo filtro.** Riesaminare alla formazione e alle revisioni produce +0,20 pp negli USA, −0,64 in Europa e −0,24 su TR. Aggiunge 53, 44 e 41 ordini. Con un giorno di ritardo il differenziale è negativo in tutti e tre i conti. Valutare solo alla formazione produce −1,79, −0,55 e +0,05 pp.

La spiegazione emerge dai piani mensili in cui il filtro avrebbe ridotto il favorito. Fino al piano successivo quel titolo ha battuto l'altro in media di 1,68 pp negli USA (18 casi) e 2,65 in Europa (10). Su TR il differenziale è −0,18 pp nei 16 piani mensili e +0,54 nei quattro intermedi. Sono differenze fra strumenti, prima degli effetti del conto. La debolezza relativa passata è risultata un motivo poco affidabile per ridurre il peso.

## 3. ET14 | Le otto combinazioni fissate prima del test

| Configurazione | USA | Europa | Trade Republic |
| --- | ---: | ---: | ---: |
| UNICA | 50,30% | 24,36% | 43,69% |
| Conferma | 52,67% | 24,36% | 43,69% |
| Stabile | 50,50% | 23,72% | 43,44% |
| Conferma + Stabile | 52,71% | 23,72% | 43,44% |
| Freno | 53,73% | 24,61% | 54,44% |
| Conferma + Freno | 56,26% | 24,61% | 54,44% |
| Stabile + Freno | 53,32% | 23,96% | 53,89% |
| Conferma + Stabile + Freno | 55,57% | 23,96% | 53,89% |

Le sei configurazioni nuove non superano tutte le condizioni economiche. In Europa il miglior vantaggio fra queste è +0,25 pp, sotto i +0,50 richiesti. Il controllo completo richiede anche nessuna perdita nei tre stress rispetto a UNICA e in base rispetto a F7, con calo massimo peggiore di non oltre 1 pp in ciascuno scenario. La soglia di crescita si applica al conto completo. Per il singolo strato di protezione valgono gli effetti sulle perdite e sulle opportunità mancate.

## 4. ET14-E | Una combinazione scelta dopo i risultati

Questa estensione deriva dai confronti precedenti. Richiede conferma su storia nuova. Congelare le seguenti regole per la simulazione parallela.

1. **Uscita.** Alla prima revisione utile ricontrollare la violazione ancora pendente usando l'ultima chiusura disponibile. Se è cessata, mantenere il titolo nel piano e proseguire il monitoraggio del picco. Mantenere la decisione ordinaria se il dato necessario manca.
2. **Recupero.** Rendere nuovamente ammissibile il titolo alla prima apertura dopo una chiusura superiore alle dieci precedenti e con rendimento positivo a cinque sedute. Conservare gli eventuali blocchi indipendenti di SHOCK_DEPTH.
3. **Peso residuo.** Finché è ammissibile un solo titolo, usare il minore tra il suo peso di piano e il 50%, prima della riserva. Un 25% resta 25%, un 75% scende al 50%. Mantenere CERTEZZA, le difese sistemiche e il calendario F7.

Con Freno, ET07 usa in condizioni ordinarie tre volte la volatilità, limitata al 5,5–12%. In allerta resta il 5,5% di UNICA. Anche Freno riporta lo stop al 5,5% quando, ipotizzando una caduta, la probabilità stimata di proseguire il ribasso supera di almeno 10 pp quella del recupero. Il modello si aggiorna mensilmente con esiti disponibili. La stima è condizionata alla caduta.

### Quanta protezione si conserva

Sulla stessa finestra di ciascuna delle 12 sospensioni originarie, sostituisco solo i pesi di quel periodo. Ogni riga è confrontata con l'assenza di quella sospensione, a parità di stop. Gli effetti medi sono in pp, con lo stesso peso per ciascun episodio.

| Conto | Δ minimo 5 | Δ saldo 5 | Δ al piano | Minimo migliore / peggiore |
| --- | ---: | ---: | ---: | ---: |
| UNICA | +0,68 | −0,89 | −0,81 | 8 / 2 |
| UNICA con correzioni | +0,61 | −0,39 | +0,20 | 8 / 1 |
| Freno | +0,87 | −1,05 | −0,96 | 8 / 2 |
| Freno con correzioni | +0,80 | −0,53 | +0,09 | 8 / 1 |

Su UNICA la correzione sacrifica in media **0,07 pp** di protezione sul minimo. Recupera **0,51 pp** al quinto giorno e **1,01 pp** fino al piano seguente. Il minimo migliora in sei episodi rispetto alla regola originale, peggiora in uno e resta uguale negli altri cinque. Questa media nasconde un rischio concentrato.

**XSD, 23 luglio 2024.** Il titolo era già fuori per stop. Il controllo della soglia ha consentito il riacquisto. Il minimo a cinque sedute ha perso 3,40 pp e il saldo 3,14 pp rispetto alla sospensione originale. Spostando le revisioni di una seduta il conto deteneva ancora XSD e annullare l'uscita costava comunque 2,98 pp sul saldo. Per UNG il 24 gennaio 2022, su un'altra fase, ricomprare dopo lo stop ha invece aggiunto 7,19 pp. Sulle cinque fasi emergono 14 revisioni da soli cinque segnali distinti per configurazione di stop. Con UNICA il titolo era assente in due casi, con Freno in uno. Separare vendita e riacquisto nel registro è utile. Un divieto automatico di rientro sarebbe prematuro.

### Rischio e operatività

Ogni cella indica **UNICA → correzioni con Freno**. La quarta colonna riporta la media del peggior 5% dei rendimenti da apertura ad apertura.

| Conto | Calo massimo | Peggior seduta | Peggior 5% | Ordini | Stop |
| --- | ---: | ---: | ---: | ---: | ---: |
| USA | −24,84% → −20,98% | −6,87% → −7,78% | −3,56% → −3,72% | 418 → 323 | 56 → 29 |
| Europa | −18,83% → −17,33% | −5,94% → −5,94% | −2,65% → −2,66% | 261 → 257 | 10 → 9 |
| Trade Republic | −26,31% → −26,25% | −7,31% → −7,31% | −3,31% → −3,34% | 399 → 350 | 37 → 22 |

Gli ordini scendono da 1.078 a 930, di cui cinque in meno grazie alle nuove correzioni. Gli stop scendono da 103 a 60 già con Freno. Il calo massimo migliora nei tre conti, ma negli USA la perdita giornaliera estrema aumenta di 0,91 pp. Il peggior 5% delle sedute peggiora leggermente in tutti e tre. La riduzione degli ordini è un vantaggio operativo, mentre le perdite giornaliere estreme rimangono un costo.

### Anno per anno

Ogni cella indica **UNICA → Freno → correzioni con Freno**. Rendimenti composti tra le prime aperture di ciascun mese, incluso l'effetto dei costi. Nel 2026¹ sono osservati dieci mesi fino all'apertura del 2 novembre. Il valore parziale resta senza annualizzazione.

| Anno | USA | Europa | Trade Republic |
| --- | ---: | ---: | ---: |
| 2022 | 24,52% → 21,43% → 31,55% | 5,38% → 5,38% → 5,58% | −10,50% → −3,50% → −3,50% |
| 2023 | 33,06% → 32,63% → 32,64% | 34,90% → 34,90% → 34,90% | 54,50% → 57,35% → 57,35% |
| 2024 | 21,35% → 20,33% → 21,89% | −1,86% → −1,86% → −0,04% | 66,82% → 66,87% → 66,87% |
| 2025 | 123,58% → 129,33% → 130,38% | 46,90% → 46,90% → 47,04% | 54,45% → 54,49% → 54,49% |
| 2026¹ | 59,18% → 79,54% → 79,55% | 39,84% → 41,20% → 41,20% | 61,61% → 108,45% → 108,45% |

### Stress, ripetibilità e dipendenza da pochi mesi

Δ CAGR in pp del conto con correzioni e Freno rispetto a UNICA sullo stesso calendario. Le prime quattro colonne usano la fase storica. L'ultima riporta la peggiore fra cinque fasi per quattro scenari in ciascun mercato.

| Conto | Base | Costi doppi¹ | Ritardo | Combinato | Minimo su 20 |
| --- | ---: | ---: | ---: | ---: | ---: |
| USA | +6,57 | +7,46 | +7,50 | +8,68 | +4,87 |
| Europa | +0,80 | +0,88 | +0,78 | +0,86 | +0,09 |
| Trade Republic | +10,76 | +11,00 | +4,10 | +4,82 | +4,10 |

¹ Raddoppia la parte proporzionale da 15 a 30 punti base per lato. Il costo fisso resta 1 per ordine. Il ritardo sposta i segnali di una seduta. Lo stress combinato aggiunge 10 punti base di attrito sugli stop oltre a costi maggiorati e ritardo.

- **Calendario.** Vantaggio positivo sul conto intero in 60 confronti su 60, sopra o pari a +0,50 pp in 54. Le prove condividono la stessa storia. Rispetto al solo Freno le correzioni migliorano 20 scenari su 20 negli USA e 16 su 20 in Europa. Su TR i 20 scenari coincidono. In Europa, nelle fasi 2 e 3 a costi ordinari, il contributo marginale è −0,13 e −0,08 pp.
- **Versioni dei prezzi.** Con la griglia precedente il vantaggio totale è +5,99, +0,80 e +12,63 pp. Con la griglia prudente è +6,57, +0,80 e +10,76 pp. Queste griglie condividono gran parte delle osservazioni.
- **Dipendenza dalle decisioni.** Ripristinando a turno ciascuno dei 9 blocchi di pesi diversi o il 5,5% in ciascuna delle 53 decisioni di stop rilevanti, il vantaggio minimo residuo sul conto completo è +4,18 pp negli USA, +0,32 in Europa e +7,64 su TR. L'Europa scende sotto lo schermo economico rimuovendo il blocco del 12–25 giugno 2024.
- **Concentrazione.** Togliendo a ciascun confronto i tre mesi più favorevoli, il differenziale logaritmico cumulato del conto completo resta positivo, di appena +0,12 punti log in Europa. Il contributo aggiuntivo delle correzioni rispetto al Freno scende a −1,70 punti log negli USA e +0,03 in Europa. Su TR è zero. Questo calcolo omette contributi mensili dalla somma e conserva i percorsi originari.
- **Incertezza.** Gli intervalli simultanei esplorativi al 95% della differenza logaritmica annualizzata rispetto a UNICA sono [−3,05, +11,60] negli USA, [−0,33, +1,61] in Europa e [−4,83, +19,26] su TR, in punti log. Tutti includono zero. Il calcolo usa 58 differenze mensili, 12.000 ricampionamenti circolari sincronizzati a blocchi di sei mesi e controlli a tre e dodici mesi. Famiglie separate di 45 confronti nel test principale e 9 nell'estensione. La selezione a posteriori resta una fonte di ottimismo.

## 5. Come proseguire senza cambiare ancora le regole

1. **Conservare tre conti paralleli** per ogni paniere, UNICA, Freno ed ET14-E con Freno. Salvare i segnali con data di disponibilità prima della prima apertura utile. Le nuove osservazioni devono essere successive al congelamento e mai usate nella scelta. Escludere dalla conferma prospettica qualsiasi finestra già trascorsa o esaminata.
2. **Per ogni sospensione** annotare stato della posizione prima della revisione, eventuale stop precedente, validità della soglia, peso residuo, disponibilità del recupero, primo riacquisto consentito ed eseguito. Confrontare il minimo e il saldo alle cinque aperture e al prossimo piano. Se non avvengono episodi, registrare l'assenza di nuove evidenze.
3. **Controllare l'esecuzione** con prezzi disponibili in quel momento, sede, ammissibilità storica, distribuzioni, spread, orari e tradabilità. Isolare gli acquisti seguiti da stop nella stessa apertura e verificare la sequenza con dati intragiornalieri prima di modificare il motore.
4. **Riesaminare il conto completo e il contributo marginale separatamente.** Applicare lo schermo economico e i controlli di concentrazione, coda e inferenza del documento unico. Il peggioramento della coda USA e la sensibilità europea rimangono questioni aperte. Lasciare fermi V01 e l'operatività reale.

## Perimetro e controlli

Test retrospettivo sul materiale privato ET11. Stato dal gennaio 2020, prezzi D2, piani F7 congelati, ranking ORIG, frequenza mensile con aggiornamenti intermedi nativi TR. Conti separati in USD per USA e in EUR per Europa e TR. Quote frazionarie e liquidità infruttifera. I rendimenti dipendono da prezzi, universo e regole simulati. La verifica del codice non certifica che i dati fossero tutti osservabili ed eseguibili storicamente.

Il protocollo principale precede i calcoli ed è conservato separatamente dall'estensione esplorativa. Ricalcolati 540 percorsi principali e di controllo. Riconciliati 156 percorsi con ET11 e 76.630 ordini d'archivio inclusa la fase iniziale. Due troncamenti storici, al 14 giugno 2024 e al 30 giugno 2025, verificano la stabilità delle decisioni precedenti con i piani congelati. Un secondo calcolo dai soli eseguiti e dai prezzi ha ricostruito i 336 percorsi dell'estensione, 160.644 ordini incluse le ripetizioni, con errore assoluto massimo sul conto inferiore a 0,000000001. Le due esecuzioni hanno prodotto file di risultato identici.

Nel pacchetto di ricerca, Protocollo.md descrive il piano iniziale, Estensione.md identifica le analisi successive e LEGGIMI.md spiega come replicare i calcoli e leggere i CSV.
