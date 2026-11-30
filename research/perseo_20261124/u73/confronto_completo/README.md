# U73 e U44 sugli stessi panieri · 82 rotazioni

**U44 ottiene un rendimento superiore e una perdita massima inferiore su tutti e tre i panieri.** Dal 2 gennaio 2020 al 2 novembre 2026 le strategie partono dagli stessi strumenti ammissibili per mercato, seguono lo stesso calendario locale dei segnali mensili e sono valutate alle stesse aperture. Sono inclusi i costi e tutte le 82 rotazioni da gennaio 2020 a ottobre 2026. La posizione di ottobre viene valorizzata all’apertura del 2 novembre.

| Paniere di origine | Strategia | Rendimento cumulato | CAGR | MaxDD | Valore finale su 10.000 |
| --- | --- | ---: | ---: | ---: | ---: |
| USA · 149 ETF | U44 | +1.176,44% | 45,16% | −22,35% | 127.644 |
| USA · 149 ETF | U73 completa | +42,63% | 5,33% | −48,24% | 14.263 |
| USA · 149 ETF | U73 a rappresentante fisso | +45,26% | 5,62% | −47,16% | 14.526 |
| Europa · 165 ETF | U44 | +371,22% | 25,46% | −25,64% | 47.122 |
| Europa · 165 ETF | U73 completa | +99,84% | 10,66% | −40,53% | 19.984 |
| Europa · 165 ETF | U73 a rappresentante fisso | +116,57% | 11,97% | −40,53% | 21.657 |
| Trade Republic · 1.846 strumenti | U44 | +356,85% | 24,90% | −26,95% | 45.685 |
| Trade Republic · 1.846 strumenti | U73 completa | +33,73% | 4,34% | −59,20% | 13.373 |
| Trade Republic · 1.846 strumenti | U73 a rappresentante fisso | +24,18% | 3,22% | −62,94% | 12.418 |

Le differenze di CAGR della U73 completa rispetto a U44 sono −39,83 punti negli USA, −14,80 in Europa e −20,55 su TR. U73 ha battuto U44 in 39 degli 82 mesi USA, 34 in Europa e 33 su TR. Le differenze riguardano il conto completo. U73 sceglie due cluster distinti e pesa gli ETF al 50/50; U44 applica anche i propri pesi, stop e rientri. Questi risultati da soli non isolano la capacità predittiva del ranking.

## Perché cambiano i numeri del test precedente

Il precedente confronto economico copriva 34 mesi e utilizzava cataloghi diversi su TR. Qui U73 è valutata sui 149 titoli USA, 165 europei e 1.846 ISIN TR del riferimento U44. La deduplicazione delle famiglie e il veto di cluster rimangono regole di U73. Si preservano le classifiche locali U72 archiviate per USA ed Europa, già prodotte sui rispettivi cataloghi di partenza. Per TR si ricostruiscono anche i rappresentanti, i cluster e le graduatorie che alimentano U73, usando i prezzi del pannello originario e l’apertura come prezzo di esecuzione e di misura delle etichette. Le conferme estere per tutti e tre i mercati sono ricalcolate sugli stessi tre cataloghi. Per questo anche alcune scelte USA ed europee differiscono dal test originario. I parametri dei modelli, le finestre, il minimo di esempi e il congelamento dei fit allo stacco di luglio rimangono quelli documentati in U73. In totale cambiano 3, 15 e 80 coppie mensili della versione completa rispetto alle scelte inizialmente pubblicate.

Per riferimento, riproducendo esattamente le scelte U73 pubblicate, sugli stessi 82 mesi i CAGR della versione completa erano 6,51% USA, 15,12% Europa e 0,67% TR. I rispettivi MaxDD erano −48,22%, −40,53% e −56,17%. L’ultima serie impiega il catalogo TR ampliato e prezzi di chiusura. Solo 62 delle sue 164 posizioni appartengono al catalogo originale di U44. Nel CSV queste righe sono identificate da PUBBLICATO. Le righe COMUNE sono quelle del confronto richiesto.

## Valutazione giornaliera

U44 proviene dai NAV autentici U60 per il periodo storico. L'ultimo tratto riprende la verifica USA U44, europea U56 e TR U59 già riconciliata da U70. I due tratti sono raccordati sul valore comune del 1º luglio 2026 senza sommare due volte il rendimento di quel giorno. Si mantengono le operazioni e le protezioni di U44. Il valore finale su 10.000 è ottenuto ribasando il NAV alla data iniziale.

U73 inizia con 10.000 in valuta di conto. A ogni rotazione ribilancia per riportare i due ETF al 50/50, con 15 punti base per lato sul movimentato e un’unità monetaria per ordine effettivo. Tra due rotazioni mantiene le quote; non si azzera il conto a gennaio 2024 o a luglio 2026. Il patrimonio giornaliero è misurato prima degli ordini, compreso l’ultimo giorno. Non si aggiunge una liquidazione fittizia. Il CAGR usa i giorni effettivi divisi per 365,25; il MaxDD è la perdita percentuale peggiore da un precedente massimo giornaliero. Si tratta di simulazioni storiche, al netto dei costi modellati e prima della fiscalità personale.

Se all’apertura manca un prezzo per la rotazione, le quote precedenti restano in portafoglio fino alla prima seduta con tutti i prezzi di apertura necessari. Si applica il conto ombra già documentato in U62 e si marca una posizione al suo ultimo prezzo disponibile quando manca una quotazione. La ricostruzione all’apertura non salta mesi: in Europa il ribilanciamento del 1º giugno 2020 passa al 2 giugno. USA e TR non hanno rotazioni rinviate per i due modelli nel confronto principale. I due ETF europei detenuti a fine maggio e i due del piano di giugno vengono così contabilizzati pur in presenza di quattro esiti individuali ignoti ai precisi estremi previsti per la classifica originale. Nei due mesi TR di novembre e dicembre 2023 solo la diagnostica con ritardo aggiuntivo ha meno di otto esiti in una graduatoria a monte: il coefficiente di rango interessato è lasciato vuoto. Le scelte e il conto principale usano l’esecuzione ordinaria.

## File e riproduzione

- [PDF](CONFRONTO_COMPLETO_U73_U44.pdf) · [Tabella completa](SINTESI.csv) · [Rendimenti per anno](ANNI.csv) · [Sottoperiodi](SOTTOPERIODI.csv).
- [Scelte alle 82 rotazioni](SCELTE_COMUNI.csv.gz) · [Esecuzioni effettive](ESECUZIONI.csv) · [Valori giornalieri](NAV.csv.gz) · [Rendimenti mensili](MESI.csv).
- [Universo TR](UNIVERSO_TR.csv.gz) · [Maturità dei fit locali di base](CALENDARIO_TR.csv) · [Controlli sui conti](CONTROLLI_CONTO.csv) · [Riconciliazione](VERIFICA.csv).

Servono gli input e la directory di replay di [U73](../README.md) e il file originale TR1846 della [procedura U62](../../u62/README.md). Dal catalogo U19 sono stati conservati anche due ISIN assenti dal successivo elenco U64. LU1377382103 replica BNP Paribas Quality Europe e LU2244387887 replica BNP Paribas Growth Europe; le due famiglie restano distinte. La prioritizzazione U64 fra cloni usa mercato verificato, data di avvio e ISIN. Le serie TR storiche e le date di rotazione sono quelle ricostruite da U60. I cataloghi sono ricostruzioni storiche e il periodo era già stato utilizzato per sviluppare il modello. [Scheda Quality Europe](https://www.justetf.com/en/etf-profile.html?isin=LU1377382103) · [Scheda Growth Europe](https://www.justetf.com/en/etf-profile.html?isin=LU2244387887).

Dalla directory di replay, indicare in CONFRONTO la cartella di questo README, in INPUTS gli archivi di origine e in TR_PREZZI il prices.npz di U64. Usare una cache nuova per ogni diverso insieme di dati o versione del codice.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python "$CONFRONTO/ricostruisci.py" --inputs "$INPUTS" --cache "$CACHE"
python "$CONFRONTO/conti_comuni.py" --inputs "$INPUTS" --tr-prezzi "$TR_PREZZI"
python "$CONFRONTO/verifica_conti.py"
python "$CONFRONTO/rapporto_pdf.py"
```

Per ciascun conto U73, un secondo calcolo ricostruisce da prezzi, quote e commissioni sia il valore prima sia il valore dopo ogni ordine e li riconcilia col motore U62. L’ultima verifica ricompone ciascun conto dai rendimenti mensili e verifica il CAGR, il drawdown e le date delle due serie. Le sedute della U73 comune coincidono tutte con quelle di U44 nel rispettivo mercato.
