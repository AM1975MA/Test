# Perseo U50 · Scegliere il sostituto con una conferma intermercato

28 novembre 2026

**La prova non ha prodotto un miglioramento operativo rispetto a U44.** Nei tre test il modello ha mantenuto il secondo ETF di U44 in tutti gli stati. La diagnosi senza filtro mostra che il contributo della conferma estera cambia fra panieri e si sposta da un paniere all'altro modificando la verifica sui corrispondenti.

## Disegno del test

U49 ha mostrato che quattro sostituti nativi ammissibili contenevano il 72,1% del vantaggio teorico disponibile negli USA, l'80,3% in Europa e il 78,9% su Trade Republic. Quattro casuali contenevano rispettivamente il 73,8%, il 78,5% e il 79,1%. Questi valori derivano dal massimo dei rami conosciuto a posteriori. U50 ha usato le stesse rose per confrontare un modello con dati locali, lo stesso modello con conferme da ETF correlati nei due mercati esteri e lo stesso modello con le conferme permutate fra candidati della stessa data. Il primo ETF, i pesi e il motore del conto provengono da U44. Il candidato selezionato può sostituire solo il secondo ETF e soltanto quando passa il filtro economico.

Le chiusure utilizzate terminano prima dell'apertura da decidere. Le correlazioni sono calcolate sui rendimenti relativi all'indice del paniere costruito dai suoi strumenti. Si escludono duplicati di ISIN identificabili e serie storiche identiche nella finestra di confronto. Le due sensibilità chiedono rispettivamente stabilità recente dell'abbinamento oppure un modello distinto per ordinare i quattro nomi e per stabilire se il primo candidato giustifica un cambio. La seconda sensibilità è stata specificata dopo aver visto il risultato principale e prima di calcolarla. Ogni stadio è addestrato sulle etichette maturate prima della decisione e con uguale peso a ogni mese.

L'intervallo comune va dall'apertura del 2 gennaio 2020 a quella del 1º luglio 2026. Sono stati ricostruiti 203 stati e 810 rami appaiati nei panieri USA149, Europa165 e Trade Republic1846. Il modello principale e la sensibilità di stabilità producono 138 previsioni per braccio a partire da marzo 2022. Il modello a due stadi ne produce 103 per braccio a partire da aprile 2023. La valutazione avanza in ordine temporale sulle matrici archiviate e usa uno storico già esplorato. Gli archivi non ricostruiscono la composizione dei cataloghi alla data di ogni seduta. Il placebo usa una singola permutazione deterministica per stato.

## Contributo delle conferme estere

Vantaggio medio del migliore candidato previsto rispetto al modello locale sui mesi con previsioni in tutti i panieri, prima del filtro sul cambio. Valori in punti base di log-patrimonio per evento, al netto dei costi del ramo. Gli intervalli al 95% sono simultanei fra mercati e varianti dei segnali all'interno di ciascun test, con blocchi di sei mesi sincronizzati.

| Paniere | Copertura primaria | Conferma primaria | Placebo primario | Conferma stabile | Conferma a due stadi |
|---|---:|---:|---:|---:|---:|
| USA | 85,5% | +32,7 (da −11,5 a +77,0) | +86,0 | −3,3 | +1,1 |
| Europa | 94,6% | +4,3 (da −29,8 a +38,5) | +16,3 | −6,9 | −48,8 |
| Trade Republic | 85,3% | −11,0 (da −28,4 a +6,3) | +43,7 | +44,9 | +16,2 |

La copertura indica che sia il candidato sia il secondo ETF U44 hanno almeno un corrispondente estero utilizzabile. I mesi comuni sono 37 nei primi due test e 26 nel modello a due stadi. Tutti gli intervalli della conferma estera rispetto al modello locale includono zero in ciascuna prova. Sullo stesso campione comune la versione primaria è superata dal placebo in tutti e tre i panieri. Nei due stadi la capacità di individuare i cambi che perderebbero più di un punto rispetto a U44 ha AUC 0,55, 0,39 e 0,30 con le conferme estere, rispettivamente su USA, Europa e TR.

## Quanto della rosa resta dopo il ranking

Si fissa il candidato che ogni modello ha classificato primo su ciascuna data. Una scelta perfetta delle date, ricostruita a posteriori, può intervenire solo quando quel candidato guadagna più di 25 punti base rispetto a U44. Il denominatore è il margine teorico ottenibile sulla stessa data scegliendo a posteriori sia quando intervenire sia quale dei quattro candidati comprare. Le percentuali sono calcolate sui soli stati con previsioni del test principale e non misurano CAGR.

| Paniere | Primo nativo | Primo del modello locale | Primo con conferma estera | Primo con conferma permutata |
|---|---:|---:|---:|---:|
| USA | 36,5% | 53,7% | 56,5% | 66,8% |
| Europa | 72,9% | 56,7% | 61,6% | 55,3% |
| Trade Republic | 68,2% | 58,9% | 54,9% | 80,3% |

Una decisione perfetta sulle date lascerebbe quindi fuori dal 38% al 45% del margine teorico della rosa con il candidato del modello intermercato principale. La percentuale varia con i corrispondenti e con il modello. Sugli stessi stati, scegliere sempre il primo del modello intermercato senza filtro ha un vantaggio medio relativo negativo in ciascun paniere.

## Conti e verifiche

| Paniere | CAGR U44 | MaxDD U44 | Sostituzioni U50 |
|---|---:|---:|---:|
| USA | 47,16% | −22,35% | 0 |
| Europa | 26,52% | −25,64% | 0 |
| Trade Republic | 28,71% | −26,95% | 0 |

Tutti i conti U50 riproducono giorno per giorno la curva U44 nello scenario corrispondente, con 15 e 30 punti base a lato più un'unità per ordine, una seduta di ritardo e stress combinato. Ricalcolati 36 rami appaiati dal conto congelato per variante. Nelle verifiche causali, alterare i prezzi usati per il matching successivi o contemporanei alla data e sostituire le etichette che non avevano ancora maturato lascia invariate le associazioni disponibili e le previsioni nei tre panieri. Sono state verificate 153 curve. Il massimo residuo contabile è 1,34 × 10⁻¹⁴, arrotondato per eccesso.

**U44 rimane il riferimento.** Per cercare informazione nuova sui candidati userei una prova sull'evoluzione del rendimento relativo del singolo ETF e sulla risposta abituale del suo cluster dopo lo stesso tipo di movimento. Lo storico individuale può contribuire in proporzione al numero di episodi già risolti e il cluster può stabilizzare i casi con poco storico. Il primo controllo dovrebbe verificare se il segnale migliora il candidato proposto rispetto al ranking nativo e al ranking locale. L'impatto del filtro sui cambi si misura poi in conto con la stessa regola nei tre panieri. Fissare le scelte prima di ogni nuova finestra e conservare le previsioni per una conferma su dati nuovi.
