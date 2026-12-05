# Dove finiscono in U100 i migliori ETF del mese successivo?

Per ciascuna delle 82 decisioni da gennaio 2020 a ottobre 2026 si prende il 10% degli ETF con il maggiore rendimento osservato fra l'apertura del mese e quella successiva. L'ultimo esito cade il 2 novembre. Si misura quanti di questi vincitori comparivano nel primo decile e nella metà superiore del ranking individuale U100. Ciascun mese ha lo stesso peso.

| Paniere | Nel primo decile U100 | Primo decile casuale, atteso | Nella metà superiore U100 |
|---|---:|---:|---:|
| Europa | 14,8% | 10,5% | 53,7% |
| USA | 14,6% | 11,2% | 43,1% |
| Trade Republic | 18,9% | 10,1% | 57,3% |

Gli insiemi previsti usano tutti i candidati alla data e il solo punteggio `neutra`. I rendimenti successivi mancanti impediscono di classificare un ETF tra i vincitori osservabili. Le selezioni sono arrotondate per eccesso. Un pareggio nel punteggio iniziale è risolto per ticker. Un pareggio sul rendimento limite assegna una quota frazionaria dei posti disponibili. L'atteso casuale è la quota di strumenti del paniere iniziale che entrano nel primo decile dopo l'arrotondamento.

## Esperimento proposto

Riaddestrare il modello individuale sull'intero paniere per prevedere l'appartenenza al miglior decile del mese successivo. Il primo confronto conserva le variabili U100, la regressione ridge, la regolarizzazione, la frequenza e il campione. Cambia solo il bersaglio dell'addestramento. Gli esempi di apprendimento devono avere esiti già maturi prima dell'apertura di decisione. La prima misura è la quota di vincitori ritrovati. La verifica economica è il rendimento del primo decile a parità di pesi, costi e calendario. Il periodo 2020–2026 è retrospettivo.

[Diagnosi per anno](diagnosi.csv) · [Punteggi e rendimenti di partenza](../../u100/risultati)
