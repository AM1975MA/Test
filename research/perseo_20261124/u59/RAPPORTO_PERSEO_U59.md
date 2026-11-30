# Perseo U59 · Revisione a calendario su TR1846 dopo luglio

30 novembre 2026

**La variante a calendario fisso U58 non passa la verifica. Mantengo U44.** Dal 1º luglio al 13 novembre 2026 la variante perde più di U44 sia sul rendimento cumulato sia sul drawdown massimo in tutti e quattro gli scenari. Anche limitando la valutazione ai quattro cicli mensili completi, il rendimento e il drawdown sono peggiori in ogni scenario.

## Risultato alle aperture, al netto dei costi simulati

| Scenario | Rendimento U44 | Rendimento calendario | Δ rendimento | MaxDD U44 | MaxDD calendario |
|---|---:|---:|---:|---:|---:|
| 15 pb per lato | −10,91% | −17,52% | −6,61 pp | −21,92% | −26,90% |
| 30 pb per lato | −12,50% | −19,79% | −7,29 pp | −22,68% | −28,22% |
| 15 pb e una seduta di ritardo | −3,22% | −10,39% | −7,16 pp | −17,69% | −21,32% |
| 30 pb, ritardo e stress stop/rientro | −9,60% | −17,75% | −8,14 pp | −18,19% | −23,68% |

Ogni scenario include un euro per ordine. Lo stress combinato applica anche 100 pb sulle uscite in stop e una seduta aggiuntiva alla conferma del rientro. Con 15 pb e senza ritardo, fino alla chiusura dei quattro cicli all'apertura del 2 novembre U44 rende −11,29% con MaxDD −18,93%, contro −16,89% e −23,10% della variante.

## Operazioni che spiegano il differenziale

| Ciclo | Revisione effettuata al calendario base | Rendimento U44 | Rendimento calendario |
|---|---|---:|---:|
| Luglio | 13 luglio, Global Mining WMIN → Switzerland XSMI | −6,32% | −7,37% |
| Agosto | Nessuna. Il piano U44 include tre strumenti dopo il ripiego al benchmark. | +13,54% | +13,54% |
| Settembre | 14 settembre, Global Mining WMIN → Hydrogen HYCN | −8,71% | −10,06% |
| Ottobre | 12 ottobre, Solar Energy S0LR → Hydrogen HYCN | −8,65% | −12,14% |
| Novembre parziale | Nessuna. Il 13 precede la seconda apertura settimanale utile. | +0,43% | −0,75% |

I rendimenti di ciclo sono misurati dalle aperture mensili allo stesso conto continuo. La differenza residua di novembre riflette lo stato accumulato prima del mese. I tre acquisti di revisione risultano nei registri degli ordini in ogni scenario. Il 14 settembre il motore nominale compra HYCN a circa €9,05 e lo vende per stop nella stessa seduta a circa €8,66. In ottobre scattano altri due stop su HYCN. Per tutte e tre le date una seconda fonte riporta un minimo inferiore alla barriera del motore. Agli stessi costi U44 registra 37 ordini e 2 stop, contro 58 ordini e 5 stop della variante. [Barre confrontate](results/VERIFICA_STOP_HYCN.csv) · [Trading 212](https://www.trading212.com/trading-instruments/invest/HYCN.DE) · [Stock Analysis](https://stockanalysis.com/quote/etr/HYCN/history/)

Il risultato riguarda tre sostituzioni e una finestra breve. Il vantaggio storico U58 non si ripete in questa estensione e il peggioramento di oltre sei punti di rendimento cumulato resta in tutti gli scenari. I dati supportano il mantenimento della cadenza U44.

## Dati e parità

L'archivio OLC108 usa le stesse quotazioni Xetra dei 1.846 ISIN originari e arriva al 13 novembre. Tutti gli ISIN si raccordano alle aperture e chiusure storiche con errore relativo massimo di circa 3,4 × 10⁻¹⁶. Nelle 97 sedute aggiunte hanno almeno un'apertura osservata 1.845 ISIN su 1.846. Il 93,7% delle aperture teoriche del catalogo ha una barra usabile. I risultati sono un replay retrospettivo fuori dalla finestra U58 su proxy Xetra. La convenzione OLC108 sul volume giornaliero scarta le barre senza scambi e va interpretata come controllo di qualità a posteriori.

La graduatoria locale di giugno torna esattamente per 1.839 ETF. I quattro nuovi segnali mensili producono 7.337 punteggi con i fit 2026 già congelati. Il test che tronca il futuro e perturba le barre del 1º ottobre lascia identici tutti i 7.342 punteggi fino al 30 settembre, giugno compreso. Si riproducono anche le 41 revisioni storiche U58, con stessa data e stesso ISIN, e tutte le valorizzazioni U44 fino al 1º luglio nei quattro scenari. Il massimo errore di riconciliazione resta sotto 10⁻⁹. [Controlli del ranking](results/QA_RANKING.json) · [Controlli del replay](results/QA_REPLAY.json)
