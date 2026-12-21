# ET189 · Tracciabilità e revisione

## Calendario del lavoro

- [ET188](https://github.com/AM1975MA/Test/commit/2ad547ab3032a9baf012e6201ac9bf0b8cf4a0bd) fornisce le strategie, le soglie economiche, le previsioni, i piani e il metodo di simulazione.
- [Piano ET189](https://github.com/AM1975MA/Test/commit/072550077825988e1ec441088de587b2049d0933) prima dei nuovi calcoli. La selezione delle finaliste deriva da dati già esaminati. Il piano protegge dal cambiare la prova in corso, senza produrre un nuovo campione.
- [Motore](https://github.com/AM1975MA/Test/commit/ccae4a8da2db1c89bbf2a99c049e839d0e34d31d) e [risultati TR](https://github.com/AM1975MA/Test/commit/6b6088261584e488e3ce90896afac26a4dccb6b6). Dopo le attribuzioni individuali è stata dichiarata la prova esplorativa su Corea e produttori di oro e rame. Non incide sul conteggio ufficiale dei superamenti.
- [Controlli USA, EU, temi e incertezza](https://github.com/AM1975MA/Test/commit/035d2c36199b484dda0956e16b3eb3b52be733d4). Usa la stessa ricetta sui tre mercati. La tassonomia per l'approfondimento identifica 14 etichette solo su TR e non è stata estesa per analogia a universi con nomi diversi.

## Integrità

| Area e prova | Percorsi originari | Ricalcoli | Eseguiti simulati totali |
|:---|---:|---:|---:|
| [TR](out/audit_TR.csv) | 2.184 | 37.945 | 20.541.126 |
| [USA](out/audit_USA.csv) | 2.184 | 17.241 | 9.410.042 |
| [EU](out/audit_EU.csv) | 2.184 | 19.318 | 8.234.338 |
| [Temi TR](out/audit_temi.csv) | — | 2.583 | 1.287.806 |
| **Totale** | **6.552** | **77.087** | **39.473.312** |

I conteggi includono la storia ereditata prima di gennaio 2024, ripetuta a ogni ricalcolo. Non sono osservazioni indipendenti. L'intero vettore di 81 misure di ciascun percorso originario è identico a ET188. Il controllo su quantità, cassa, patrimonio, costi, stop e prezzi è applicato a ciascuna simulazione. Errore sul patrimonio inferiore a 5 × 10⁻¹⁰ in unità di conto. Nessun nuovo addestramento. Gli avvisi provengono dal modello DIN di ET188 con trasferimento per identità della coppia.

## Controprova indipendente

Una seconda implementazione ha ricostruito i 2.184 percorsi TR dalle quotazioni e dagli eseguiti di ET188. Scarti massimi inferiori a 3 × 10⁻¹⁵ sui logaritmi mensili e a 2 × 10⁻¹⁵ sui cali e sui contributi per titolo. Verificati recuperi e coda giornaliera. Ripetendo le esclusioni con lo stesso broker ET186 e i piani originari ha confermato tutti i 37.945 CAGR TR e i minimi dei 546 confronti conto per conto. Ha riscontrato in modo separato etichette, pesi del 5 maggio, misure dei temi, intervalli E0013 rispetto a E14 e i 21 e 7 superamenti residui. In assenza di intervalli diversi dal controllo, ora si riportano zero decisioni diverse. È il caso di E14 sul catalogo TR. Nessun cambiamento ai rendimenti.

Il controllo indipendente condivide prezzi e logica del broker. Non convalida i prezzi di mercato né la possibilità di eseguire le operazioni simulate. Le prove USA ed EU e la ricostruzione delle bande ET188 rispetto a UNICA hanno controlli interni.

## Limiti di inferenza

Le 90 composizioni per area hanno in comune date, opportunità e una parte dei fondi. Il catalogo è un altro scenario della stessa storia. Le finestre mobili e i 58 mesi non creano periodi indipendenti. Per i modelli su UNICA manteniamo i limiti simultanei della famiglia originale di ET188. Per E0013 contro E14 sono disponibili solo intervalli percentili descrittivi a scelta già avvenuta. I 4.000 calendari circolari comuni per lunghezze 6, 3 e 12 mesi mantengono le decisioni già calcolate. Non includono una nuova ricerca delle regole o una ristima dei modelli.

Il raggruppamento per tema è stato scelto dopo l'osservazione delle attribuzioni. Mettere in liquidità più settori riduce anche l'esposizione e può cambiare l'attivazione delle protezioni. I risultati aiutano a identificare la dipendenza storica. Non quantificano il rendimento atteso, il rendimento di una graduatoria ricalcolata o la probabilità futura di una perdita.
