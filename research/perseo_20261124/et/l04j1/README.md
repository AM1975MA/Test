# Il segno degli estremi sugli ETF scelti da Perseo

**Risultato per Trade Republic.** Terrei in osservazione la frequenza mensile del catalogo, indicata con C in questa prova. Sui titolari F7 l’errore di probabilità del segno scende del 7,34% rispetto alla frequenza storica precedente. C dà la stessa stima direzionale a tutti gli ETF del mese. Non permette di scegliere quale dei due titolari salirà. Mantengo ORIG, F7 e le protezioni di UNICA.

34 rinnovi mensili per area da gennaio 2024 a ottobre 2026. La previsione riguarda le venti sedute dalla prima apertura P01 alla ventesima chiusura. Un estremo è un rendimento di almeno +3% o al massimo −3%. La prova riguarda le linee ETF degli archivi Perseo. TR è il mercato di interesse, USA ed EU sono verifiche di trasferibilità. I calendari e alcune esposizioni si sovrappongono.

## 1. La probabilità più utile

Il Brier condizionale è la media dell’errore quadratico fra la probabilità di rialzo e il risultato binario, limitata agli estremi. Valori inferiori indicano previsioni migliori. Ogni data con estremi ha lo stesso peso e ogni famiglia divide la propria quota fra le sue linee. Gli estremi sono identificabili soltanto a posteriori.

| F7 | Esiti su 68 | Estremi | Base f | Modello J1 | Solo storia F7 | Catalogo C | Riduzione C |
|:---|---:|---:|---:|---:|---:|---:|---:|
| TR | 66 | 46 | 0,22432 | 0,22729 | 0,21922 | **0,20786** | 7,34% |
| USA | 68 | 52 | 0,24014 | 0,24121 | 0,24058 | **0,23609** | 1,69% |
| EU | 66 | 33 | 0,21847 | 0,22393 | **0,19739** | 0,20648 | 5,49% |

**Che cosa cambia.** La frequenza f di L04S1 usa aperture giornaliere storiche e un sottocampione di famiglie. C incorpora le aperture mensili del catalogo idoneo del singolo mercato. Per ciascun mese già concluso con estremi si calcola la quota u di rialzi forti tra gli estremi, dando uguale peso alle famiglie. Alla data t si usano solo le n osservazioni con uscita strettamente anteriore all’ingresso.

**C = (12 × f + somma delle n quote u) / (12 + n).** Il peso 12, fissato prima dell’estensione, equivale a un anno di rinnovi. Con zero mesi conclusi C coincide con f. La variante specifica usa soltanto gli esiti del gruppo da valutare. La lettera C qui identifica il controllo di J1b, distinto dal modello ordinale di L04S1.

Nei 31 mesi TR con estremi F7, la quota media osservata di rialzi è il 70,97%. La base f stima il 56,84%, J1 il 55,26% e C il 63,78%. C attenua la sottostima dei rialzi. Anche una fase di mercato favorevole può spiegare questo vantaggio. In EU la stima specifica di F7 ottiene il Brier migliore su soli 23 mesi informativi.

**Previsione prima di conoscere l’esito.** Per ogni ETF B è la probabilità di movimento forte di L04S1. Le probabilità assegnate sono B × C al rialzo forte, 1 − B al centro e B × (1 − C) al ribasso forte. Il Brier a tre classi somma i tre errori quadratici su tutti gli esiti osservabili. Su F7 scende da 0,54897 a 0,52772 in TR, da 0,63049 a 0,62038 negli USA e da 0,61357 a 0,60751 in EU. Il contributo direzionale di C è comune a tutti. La differenza fra ETF proviene da B.

## 2. Quanto regge il vantaggio di C

Il guadagno è Brier della base meno Brier di C. Le bande seguenti usano blocchi circolari di sei mesi, 20.000 ricampionamenti appaiati e correzione su nove confronti esplorati. Il calcolo a tre mesi dà la stessa conclusione. I 90 panieri di ciascun mercato riutilizzano date e strumenti. Le vittorie confrontano il Brier condizionale nei singoli panieri con lo stesso modello allenato sul catalogo.

| F7 | Guadagno | Banda a 6 mesi | Panieri migliori | Mediana panieri | Dopo i primi 12 mesi |
|:---|---:|:---|---:|---:|---:|
| TR | +0,01646 | −0,01605 a +0,04489 | 76/90 | +0,01104 | +0,01623 |
| USA | +0,00405 | −0,01970 a +0,02384 | 62/90 | +0,00330 | +0,00259 |
| EU | +0,01199 | −0,00257 a +0,02681 | 82/90 | +0,00654 | +0,01601 |

C migliora il Brier condizionale in tutti i nove incroci tra tre mercati e tre gruppi, F7, decile ORIG e primi dieci ORIG. Le nove bande includono zero. In TR, omettendo a turno un anno dal punteggio F7, il vantaggio va da +0,01404 a +0,01900. Negli USA cambia segno. Le omissioni non riaddestrano i modelli.

L’estensione J1b è stata progettata dopo aver osservato J1. Il confronto su C è esplorativo anche all’interno dell’estensione. Le verifiche statistiche non cancellano la selezione delle ipotesi su questo storico. L’indicatore sequenziale E di C su F7 vale 1,88 in TR, 1,23 negli USA e 1,35 in EU. È molto lontano dal riferimento 20 per una singola ipotesi preventiva. La prova verifica una precisa ipotesi sulla quota media condizionale di rialzi, descritta nel piano B. Non misura il rendimento.

## 3. Perché il nuovo segnale ETF per ETF non supera la prova

J1 apprende le differenze fra ETF nella stessa seduta. Usa i ranghi della volatilità e delle componenti previste di mercato, gruppo e residuo rapportate alla volatilità. Rimuove la media di ciascuna data di addestramento e stima una regressione ridge con regolarizzazione fissa. Il segnale positivo scatta quando la quota stimata supera f. Il precedente segnale R è positivo se il residuo previsto è almeno zero.

| Area e selezione | Estremi | Accuratezza R | Accuratezza J1 | Differenza |
|:---|---:|---:|---:|---:|
| TR, catalogo | 12.957 | 55,49% | 54,38% | −1,11 pp |
| TR, decile ORIG | 2.410 | 54,73% | 56,06% | +1,33 pp |
| TR, titolari F7 | 46 | 48,48% | 58,59% | +10,10 pp |
| USA, catalogo | 1.177 | 56,46% | 50,79% | −5,67 pp |
| USA, decile ORIG | 197 | 62,24% | 55,77% | −6,47 pp |
| USA, titolari F7 | 52 | 56,60% | 52,71% | −3,90 pp |
| EU, catalogo | 1.584 | 53,23% | 54,84% | +1,62 pp |
| EU, decile ORIG | 285 | 49,36% | 48,25% | −1,11 pp |
| EU, titolari F7 | 33 | 57,78% | 46,94% | −10,83 pp |

L’accuratezza bilanciata è la media dei richiami dei rialzi e dei ribassi ponderati. Su F7 TR, J1 riconosce 9 rialzi su 33 e 12 ribassi su 13. R ne riconosceva 6 e 11. Le quattro correzioni cadono a luglio 2024, dicembre 2025, gennaio e febbraio 2026. Tre sono consecutive. Solo quattro mesi contengono contemporaneamente rialzi e ribassi forti. L’intervallo corretto a sei mesi del vantaggio va da 0 a +26,36 punti. Un conteggio grezzo di 21 successi su 46 risponde a una domanda diversa dal 58,59% bilanciato.

**Nessuno dei quattro controlli primari TR supera il criterio fissato.** Nel decile ORIG, le bande a sei mesi sono da −5,53 a +7,12 punti per l’accuratezza e da −0,00420 a +0,00586 per il guadagno di Brier. Su F7 il guadagno di Brier è −0,00297, con banda da −0,01159 a +0,00500. Le bande a tre mesi includono anch’esse zero. Nei 90 panieri TR J1 migliora entrambe le misure in 74 casi sul decile ORIG e solo in 16 su F7.

Togliendo il residuo da J1, su F7 TR il Brier migliora da 0,22729 a 0,22517. Resta peggiore della base. Nel decile ORIG l’effetto cambia verso. Su TR mancano 560 esiti su 4.661 nel decile e due su 68 tra i titolari. Attribuendo ai mancanti ogni possibile classe, il guadagno di Brier grezzo per linea di J1 nel decile può cambiare segno. Su F7 resta negativo.

## 4. Effetto della scelta dei dieci

Tra i primi venti ORIG sono selezionati i dieci con probabilità di rialzo forte meno probabilità di ribasso forte più elevata secondo J1. Il confronto con i dieci ORIG richiede dieci esiti per entrambi nella stessa data. Il saldo conta rialzi forti meno ribassi forti per 100 posti. La media lorda equipondera i dieci rendimenti a venti sedute e poi le date.

| Area | Mesi completi | Variazione saldo | Media ORIG | Media J1 | Variazione ribassi per 100 |
|:---|---:|---:|---:|---:|---:|
| TR | 15/34 | −10,00 | 3,44% | 3,47% | +7,33 |
| USA | 34/34 | +2,06 | 1,77% | 1,35% | −5,29 |
| EU | 12/34 | +12,50 | 1,65% | 2,89% | −9,17 |

Su TR il guadagno medio lordo è appena 0,03 punti per finestra e aumenta il numero di ribassi forti. Le finestre possono sovrapporsi e i mesi completi cambiano fra confronti. Nessun calcolo di ordini, costi, fiscalità, drawdown o CAGR di UNICA. I dati non certificano la disponibilità storica di ogni titolo sul broker né eliminano il rischio di sopravvivenza.

## 5. Controlli e prossimo test

**Verifica con Julius.** Su 6.000 serie sintetiche gaussiane di 34 osservazioni per scenario, a media vera nulla, ho verificato la frequenza con cui le bande a tre e sei mesi escludono entrambe zero nello stesso verso. Con 5.000 ricampionamenti per lunghezza, risulta 2,85% senza autocorrelazione, 5,20% con autocorrelazione 0,3 e 11,87% con 0,6. La soglia nominale per confronto è 1,25%. È una prova di sensibilità sulla media, distinta dal calcolo sulle osservazioni ETF. Non è una stima del tasso d’errore effettivo di Perseo. Nessun dato privato di Perseo è stato trasferito a Julius.

**Verifica locale.** I tre archivi sono identificati dalle impronte nella replica. Le previsioni mensili sono congelate prima del punteggio. Il primo rinnovo non usa dati futuri e ogni aggiornamento esclude i movimenti ancora aperti. Il secondo calcolo riconcilia campioni e accuratezza di R con L04S2, ricalcola J1 in 18 combinazioni e verifica C in nove. Si tratta di controlli interni sulle stesse fonti.

**Prossimo test proposto.** Congelare C come confronto per le prossime aperture con dati effettivamente nuovi, archiviare composizione e prezzi eseguibili prima di osservare gli esiti e mantenere ORIG e F7 fissi. Misurare separatamente il Brier a tre classi e la capacità di distinguere gli ETF nella stessa data. Un miglioramento del solo livello comune non giustifica un filtro sui singoli titoli.

[Piano J1](https://github.com/AM1975MA/Test/blob/1c4dc213db42846ea9464dee3f545f2949af7437/research/perseo_20261124/et/l04j1/PIANO.md) · [Blocco J1](https://github.com/AM1975MA/Test/commit/5b82897e66683d4799b9ca0b9b336bf059307971) · [Esiti primari e piano B](https://github.com/AM1975MA/Test/commit/115405abb5d518c1ea4da68121bfdfe89c5fdbb7) · [Validazione temporale](https://otexts.com/fpptr/tscv.html) · [Valutazione delle probabilità](https://stat.uw.edu/research/tech-reports/strictly-proper-scoring-rules-prediction-and-estimation)
