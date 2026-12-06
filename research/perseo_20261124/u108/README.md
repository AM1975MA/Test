# U108 · Recupero del rendimento storico Perseo

Negli USA le posizioni effettivamente detenute da U90 dopo la prima seduta del mese aiutano a scegliere due ETF locali per la seduta seguente. Il conto regionale sale dal 20,39% al **35,09% di CAGR netto**. Alla stessa apertura di esecuzione il controllo regionale rende il 22,21%. In Europa funziona meglio la sostituzione con ETF regionali economicamente affini, che porta U94 dal 14,33% al **15,05%**. Su Trade Republic il conto U90 originale rende ancora **31,83%** applicando il filtro di ammissibilità degli strumenti. La migliore nuova prova con due soli ETF si ferma al **20,76%**.

## Confronto alle stesse date

Dal 2 gennaio 2020 all’apertura del 2 novembre 2026, 82 cicli mensili. Capitale iniziale 10.000, 15 punti base per lato e un’unità monetaria per ordine, prima delle imposte. I panieri attuali contengono 76 ETF USA, 159 europei e 1.848 TR. Il massimo drawdown usa le aperture giornaliere.

| CAGR netto | USA | Europa | TR |
|---|---:|---:|---:|
| U90 originale | 47,49% | 24,80% | 31,83% |
| U90 con filtro sugli ordini, quota esclusa in cassa | 18,07% | 4,55% | 31,83% |
| U93 regionale | 20,39% | 8,04% | 18,43% |
| U94, seconda famiglia per forza annuale | 7,42% | 14,33% | 15,62% |
| Coppia mensile U90 ammissibile, completata con U93 | 25,59% | 8,62% | 20,41% |
| Forza persistente su due intervalli distinti | 23,18% | 6,64% | −5,87% |
| Coppia mensile U90 con omologhi U91 e rosa U94 | 18,24% | 15,05% | 18,82% |
| U93 con esecuzione dalla seconda seduta | 22,21% | 5,71% | 12,37% |
| **Posizioni effettive U90, disponibili dalla seconda seduta** | **35,09%** | **9,78%** | **20,76%** |

Nel confronto sul calendario di ETF Trader V2, dal 2 gennaio 2020 al 1º luglio 2026, la nuova candidata USA basata sulle posizioni rende **32,82%**, contro il **35,75%** della curva ETF Trader V2 a 149 ETF e il **49,68%** di U90 storico USA. Gli universi di investimento differiscono. [Confronto storico e provenienza della NAV V2](../confronto_storico_20261206/README.md)

## Perché funziona in misura diversa

Il registro mensile usato per ponderare le coppie U90 omette mesi in cui il conto aveva comunque operato. La prova POSIZIONI ricostruisce le quantità effettive dagli ordini, inclusi gli stop della prima seduta. Usa le quantità rimaste dopo quella seduta e i prezzi della sua apertura per ordinare le esposizioni. Quando il benchmark accompagna due posizioni rischiose lo esclude dalla rosa. Dà precedenza alle famiglie ammissibili, prova gli omologhi economici registrati in U91 per gli strumenti esclusi e completa la coppia con la selezione regionale. La scelta avviene dal successivo open locale. I cluster e la deduplicazione impiegano dati disponibili alla formazione. La stessa regola di peso a 63 sedute di U90 e le protezioni del motore nativo U93 gestiscono i due titoli. Le coppie che richiederebbero di attivare la riserva esterna usano il ripiego regionale. Il codice verifica che questa riserva rimanga inattiva nel replay regionale.

Il filtro sugli ordini isola l’ammissibilità. Il conto ombra usa i segnali e gli stati del portafoglio U90 storico e conserva la riserva originale. Il filtro esegue soltanto le linee ammesse, ricalcola quantità e costi sul suo capitale, limita gli acquisti alla cassa disponibile e applica lo stop dello strumento alla frazione effettivamente detenuta. L’elaborazione di un’apertura precede qualsiasi stop intragiornaliero. Si tratta di una ricostruzione condizionata al flusso storico di U90. In assenza del filtro il calcolo riproduce le NAV registrate con errore inferiore a 0,000001 unità monetarie. Il conto ombra condizionato e le strategie native a due ETF hanno regole operative differenti.

| Ordini e contributi del conto U90 prima dell’apertura finale | USA | Europa | TR |
|---|---:|---:|---:|
| Acquisti ammessi / acquisti effettuati | 169/346 | 149/272 | 332/332 |
| Contributo lordo degli strumenti esclusi, in valuta di conto | 89.236 | 30.512 | 0 |
| Sedute concluse con più di due strumenti | 7 | 566 | 441 |

Questi contributi seguono il capitale via via investito dal conto storico. La simulazione con la quota esclusa in cassa misura direttamente il risultato di quella sostituzione. Per TR la verifica riguarda l’appartenenza al catalogo ricostruito dal progetto. La disponibilità commerciale di ogni ISIN presso il broker a ogni data resta incerta.

## Robustezza

| Candidata regionale a due ETF | CAGR | MaxDD | CAGR a 30 pb | CAGR con un open di ritardo ulteriore | CAGR escluso il 2025 |
|---|---:|---:|---:|---:|---:|
| USA, posizioni effettive | 35,09% | −29,52% | 29,65% | 31,66% | 26,36% |
| Europa, omologhi | 15,05% | −27,12% | 11,00% | 15,23% | 10,95% |
| TR, posizioni effettive | 20,76% | −32,28% | 15,48% | 22,38% | 15,17% |

Il 2025 è il miglior anno solare completo di ciascuna delle tre candidate in tabella. Tolto lo stesso anno, U93 realizza rispettivamente 15,92%, 7,11% e 14,82%. Per il conto storico TR l’anno migliore è il 2023. Senza il 2023 U90 rende il 25,70%, senza il 2025 il 30,75%. I CAGR con esclusioni concatenano i mesi rimasti e annualizzano sulla loro durata effettiva.

L’effetto USA è più forte nella seconda parte del campione. POSIZIONI rende il 19,34% fino alla prima apertura del 2024 e il 60,93% da allora. In Europa gli omologhi aggiungono 0,72 punti a U94 nell’intero periodo e il drawdown passa da −25,76% a −27,12%. Su TR la selezione da seconda seduta conserva soltanto 0,35 punti su U93 senza il 2025. I confronti sono retrospettivi. Le tre migliori scelte per mercato sono identificate dopo il test. Il progetto aveva già analizzato questi anni e la costruzione con posizioni effettive è stata motivata dai risultati della prima analisi. Servono periodi successivi per verificare la tenuta.

[Esclusione del miglior anno e del 2025](risultati/esclusioni.csv) · [Anni solari e 2026 parziale](risultati/annuali.csv) · [Vincitori del decile per coppia](risultati/vincitori.csv) · [Riconciliazione U90](risultati/filtro_audit.csv)

## Riproduzione

Usare le barre U92 e gli archivi di mercato con gli hash registrati in U92 e U93, compreso il pacchetto del rientro U30. Dalla directory U108, per ogni mercato eseguire `python selezione.py MERCATO CACHE INPUT` e `python posizioni.py MERCATO CACHE INPUT`. Quindi eseguire `python conto_storico.py`, `python sintesi.py` e `python vincitori.py CACHE`. Il sottopercorso `risultati/` contiene le decisioni, gli ordini, i rendimenti mensili, le verifiche di prefisso al 14 giugno 2024 e le metriche. Il controllo U93 e la candidata U94 riproducono le rispettive NAV pubblicate.

Il conteggio dei vincitori usa il decile più redditizio delle famiglie negoziabili osservabili con dati di prezzo a entrambe le aperture. `measured` riporta il denominatore effettivo. Per le strategie eseguite dalla seconda seduta, la classificazione usa soltanto gli 81 cicli completi tra due seconde aperture prima del limite del backtest. Per le altre si usano gli 82 cicli fra prime aperture. In caso di parità al limite del decile sono ammesse tutte le famiglie a pari merito.
