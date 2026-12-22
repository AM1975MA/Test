# L04S3 · Quanto pesa ogni componente sul segno?

**Decisione del 23 dicembre 2026.** Su Trade Republic manterrei il residuo originale di ET172 come confronto di ricerca. Il candidato da verificare su nuove date è il segnale settoriale applicato agli ETF per cui L03 prevede la maggiore ampiezza. Il modello completo peggiora il risultato sul catalogo. Nessun cambiamento a ORIG, F7, UNICA o alle protezioni.

## 1 · Quanto cambia l’accuratezza su TR

Abbiamo valutato le prime aperture di 34 rinnovi mensili da gennaio 2024 a ottobre 2026. Un movimento forte corrisponde a un rendimento dall’apertura alla ventesima chiusura di almeno +3% o al massimo −3%. La previsione precede il movimento. L’accuratezza sul segno riguarda soltanto i casi in cui il movimento forte si è poi verificato.

L’accuratezza bilanciata (BA) è la media fra la quota di rialzi riconosciuti e quella di ribassi riconosciuti. Una previsione costante vale il 50%. Fra gli estremi valutabili ogni data ha uguale peso, suddiviso fra le famiglie e poi fra le linee. Le due quote derivano dai conteggi ponderati complessivi.

| Componente | BA usata da sola | Contributo medio | Variazione aggiungendola per ultima | Segni che cambiano |
|---|---:|---:|---:|---:|
| Mercato M | 41,24% | −6,17 punti | −5,46 punti | 20,62% |
| Settore S | 54,79% | +5,69 punti | +4,71 punti | 24,25% |
| Residuo nuovo R | 46,55% | −1,30 punti | −1,04 punti | 3,54% |

Abbiamo riaddestrato il modello per tutti gli otto sottoinsiemi dei tre segnali. Il contributo Shapley è la media dei punti aggiunti in ciascuno dei sei possibili ordini di ingresso. Le variazioni dell’ultima colonna confrontano il modello completo con quello privo del singolo segnale sugli stessi estremi ponderati. La somma dei contributi spiega il passaggio dal 50% al **48,22%**. Il residuo originale di ET172, usato direttamente, arriva al **55,49%**.

Su 12.957 movimenti forti, aggiungendo il settore per ultimo si correggono 1.729 errori e se ne introducono 1.311. Il mercato ne corregge 1.100 e ne introduce 1.724. Questi sono conteggi grezzi. Il risultato negativo riguarda la specifica previsione di mercato utilizzata. Non giustifica invertirla.

## 2 · Stabilità nel tempo

| Periodo TR | M, punti | S, punti | R, punti | BA completa | BA solo S | BA residuo originale |
|---|---:|---:|---:|---:|---:|---:|
| 2024 | −4,17 | +5,23 | −1,67 | 49,39% | 50,28% | 59,96% |
| 2025 | −12,48 | +1,78 | +1,60 | 40,90% | 54,86% | 53,05% |
| Gen–ott 2026 | +0,24 | +9,47 | −3,55 | 56,16% | 58,77% | 52,69% |

Il settore è l’unica componente con contributo positivo in tutti e tre i periodi TR. Il solo settore e il residuo originale superano il 50% in 23 rinnovi su 34 ciascuno. Il modello completo ci riesce in 18.

| Quattro verifiche primarie TR | Stima in punti | Banda con blocchi di 3 rinnovi | Banda con blocchi di 6 |
|---|---:|---:|---:|
| M | −6,17 | da −16,22 a +1,91 | da −16,44 a +1,33 |
| S | +5,69 | da −0,19 a +11,38 | da +1,05 a +10,53 |
| R | −1,30 | da −4,12 a +1,28 | da −4,10 a +1,60 |
| Completo meno residuo originale | −7,27 | da −16,31 a +2,14 | da −15,92 a +1,72 |

**Nessuno dei quattro contrasti supera la regola fissata prima degli esiti.** Le bande devono escludere zero nello stesso verso a entrambe le lunghezze e il verso deve reggere omettendo ciascun anno. Il contributo settoriale lascia fuori lo zero solo nella banda a sei mesi. Bootstrap circolare appaiato di 5.000 repliche per lunghezza, correzione di Bonferroni sui quattro confronti per lunghezza, nessuna replica primaria priva di una classe. Con 34 rinnovi le bande sono approssimative e riguardano le previsioni congelate.

**Stabilità della chiamata.** Nelle 44.903 coppie ETF–mese consecutive del catalogo, il residuo originale cambia segno nel 19,59% dei casi, il settore nel 43,67%, il modello completo nel 38,02%. Fra le 5.444 coppie con due estremi consecutivi, il verso effettivo si inverte 1.909 volte. Il settore segnala un cambio in 755 di questi casi e cambia anche 1.624 volte a verso invariato. Il residuo originale dà rispettivamente 504 e 850 cambi. Rilevare un cambio non implica aver previsto entrambi i segni correttamente.

## 3 · Il caso L03 e i titolari F7

| Perimetro TR | Estremi | Residuo originale | Settore | Settore e residuo nuovo | Completo |
|---|---:|---:|---:|---:|---:|
| Catalogo | 12.957 | 55,49% | 54,79% | 53,68% | 48,22% |
| Decile ORIG | 2.410 | 54,73% | 55,59% | 54,56% | 48,74% |
| Primi 10 ORIG | 205 | 53,74% | 49,52% | 46,50% | 50,57% |
| Decile A2 di L03 | 2.659 | 50,78% | 59,89% | 58,50% | 54,44% |
| Coppia F7 | 46 | 48,48% | 61,87% | 63,01% | 54,67% |

A2 ordina gli ETF per lo scostamento mensile atteso dalla mediana. Selezioniamo prima degli esiti il 10% con ampiezza maggiore. Dei 4.661 posti, 3.961 hanno esito osservabile e 2.659 superano la soglia assoluta. Il solo settore raggiunge il **59,14%, 59,04% e 62,95%** nei tre periodi. Il vantaggio rispetto al residuo originale è positivo in tutti i 90 panieri TR, con mediana di +8,80 punti. Gli stessi panieri condividono titoli e date.

**Il costo è nei ribassi mancati.** Nel decile A2, su 1.559 rialzi forti il settore ne riconosce 1.113 contro 369 del residuo originale. Su 1.100 ribassi ne riconosce 519 contro 842. I richiami ponderati del settore sono 72,09% e 47,69%. Fra mesi consecutivi nella selezione, il suo segno cambia nel 40,02% dei casi contro il 22,33% del residuo originale.

**Controllo esplorativo dopo il risultato.** Il vantaggio di +9,11 punti nel decile A2 ha intervallo marginale al 95% da +3,19 a +14,62 con blocchi di tre mesi e da +4,49 a +13,50 con sei. Considerando insieme i sette sottoinsiemi non vuoti e sette perimetri TR, il controllo supplementare su 49 confronti allarga le bande rispettivamente a [−1,01 / +18,06] e [+1,59 / +16,00]. Sono 100.000 ricampionamenti per lunghezza, con correzione Bonferroni. Anche questa lettura resta esplorativa.

**F7.** Su 68 titolari mensili, 66 esiti disponibili e 46 estremi. I rialzi e i ribassi forti convivono in appena quattro rinnovi. Settore e nuovo residuo insieme riconoscono 23 rialzi su 33 e 7 ribassi su 13, contro 6 e 11 del residuo originale. Il 63,01% scende al 49,41% nel 2025. L’intervallo marginale al 95% del vantaggio include zero con entrambi i blocchi. Sui 90 panieri F7 la coppia di segnali supera il vecchio residuo in 70 casi, con BA mediana del 59,59%. Ricerca da confermare.

## 4 · Cosa si trasferisce

| Catalogo | M, punti | S, punti | R, punti | BA completa | BA residuo originale | BA solo S nel decile A2 |
|---|---:|---:|---:|---:|---:|---:|
| TR | −6,17 | +5,69 | −1,30 | 48,22% | 55,49% | 59,89% |
| EU | −4,77 | +1,20 | +5,94 | 52,37% | 53,23% | 56,25% |
| USA | −5,25 | +3,56 | +3,67 | 51,98% | 56,46% | 47,01% |

Sui 90 panieri per area, il contributo medio del settore al modello è positivo in tutti i panieri di ogni mercato. Diverso il confronto fra settore usato da solo e residuo originale. Nel decile A2 il primo prevale in 90 panieri TR, 67 EU e appena 1 USA. Su F7 il settore da solo vale 39,17% EU e 44,81% USA. L’effetto della selezione cambia molto secondo il mercato. Nel controllo EU il nuovo residuo supera le due bande di stabilità sul catalogo. EU e USA restano controlli secondari.

Su TR, eliminando dalla valutazione i nove ETF settoriali di riferimento il contributo S resta +5,63 punti. Il completo vale il 48,06%. Con i gruppi statistici ET165 al posto dei settori, il completo sul catalogo vale 45,59% e il contributo medio del gruppo +0,97 punti. Il nuovo residuo è ciò che resta dopo aver sottratto mercato e settori. Il vecchio residuo è ciò che resta dopo aver sottratto mercato e gruppi di correlazione.

## 5 · Perché il segno cambia

Sul catalogo TR, nelle 33 date in cui tutti i nove riferimenti hanno un esito valido, il mercato realizzato ha lo stesso verso del rendimento finale nel 78,26% degli estremi ponderati. Prevedere il verso di quella componente riesce solo al 37,23% di BA. Il settore realizzato concorda col risultato nel 72,59% dei casi e la sua previsione coglie il proprio segno al 51,52% di BA. Per il residuo nuovo le due misure sono 85,63% e 54,39%. Queste concordanze si sovrappongono e non sono quote da sommare.

Togliendo dal rendimento logaritmico realizzato una componente per volta, il segno cambia nel 7,49% dei casi per M, 2,66% per S e 12,36% per R. Sono identità contabili a posteriori su 12.937 estremi. Il rendimento di ciascun ETF può contribuire alla media del mercato e il residuo è definito per differenza. Nessuno di questi valori realizzati entra nel pronostico corrente.

**La trasformazione del segnale conta.** Per le somme dirette, senza la seconda regressione, l’attribuzione è −7,43 punti M, +2,23 S e +3,32 R. Il contributo del nuovo residuo diventa negativo nella versione calibrata. Attribuirlo a una proprietà permanente del residuo sarebbe fuorviante.

## 6 · Due code e walk-forward

Ogni stima produce la probabilità di movimento forte p e la probabilità condizionata di rialzo q fra i movimenti forti. Si ottengono P+ = p × q, P− = p × (1 − q) e D = 2q − 1. La soglia primaria è la frequenza q₀ dei rialzi estremi appresa sul passato, con pari peso per data. Essa misura se il segnale sposta la probabilità sopra la base storica. La soglia diretta di D equivale a q ≥ 0,5.

Il segno diretto di D sul catalogo TR ha BA 49,14%, con richiamo rialzi 90,12% e ribassi 8,17%. Su F7 arriva al 61,62% ma intercetta solo 3 ribassi su 13. Il Brier condizionale sul catalogo, dove un valore minore è preferibile, passa da 0,23454 per la frequenza storica a 0,23267 per S e 0,23857 per MSR. Il Brier a tre classi è rispettivamente 0,45212, 0,45129 e 0,45405. Nel decile A2 il Brier condizionale scende da 0,24381 a 0,23798 con S.

- M usa la media degli ETF idonei del mercato pesata per famiglia. S usa esposizioni stimate sulle 120 sedute precedenti il rinnovo ai differenziali di nove ETF settoriali, depurati dal mercato e centrati fra loro. I riferimenti europei di banche, auto, alimenti e bevande e risorse di base sono più stretti di quelli USA. Essi misurano esposizione ai fattori, anche su ETF misti. Non disponiamo della composizione settoriale giornaliera di ciascun fondo.
- Il primo stadio parte nel 2022. Il secondo usa previsioni storiche dal quarto piano 2022 e due regressioni logistiche penalizzate. Solo chiusure anteriori al rinnovo entrano nella stima. I rendimenti in attesa di maturare restano esclusi. Le prime aperture P01 del test sono 55.088, di cui 44.700 con esito disponibile. La regola richiede prezzi validi e volume positivo per venti sedute, senza sostituire le linee scartate.
- Ricalcolo indipendente di 174 piani, 1.711.040 righe giornaliere e 1.762.816 probabilità. Scarto massimo delle probabilità inferiore a un miliardesimo. Tagli di verifica a inizio, metà e fine campione per le tre aree, con previsioni immutate rimuovendo i prezzi dalla data di ingresso. Controprova dei punteggi dai prezzi Q.
- La sequenza temporale è verificata sui cataloghi congelati e sui prezzi corretti. Mancano le versioni storiche di ogni revisione e lo storico è già stato esplorato. Il test misura utilità predittiva condizionata al modello. Non identifica effetti economici causali o profitti eseguibili.

## 7 · Decisione e tracciabilità

Congelare per un controllo futuro il segnale settoriale sul decile A2 e confrontarlo con il residuo originale sulle stesse nuove date. Tenere separati rialzi intercettati, ribassi mancati e cambi di segno. Su F7 la combinazione settore e residuo resta esplorativa. Nessuna decisione operativa.

[Piano](https://github.com/AM1975MA/Test/blob/b50d989d056d00b9f5ec0be33f4f05410c3e4118/research/perseo_20261124/et/l04s3/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/a191c7e8f097c8e46271ef5d62df165657e517f6) · [Risultati primari](https://github.com/AM1975MA/Test/commit/1ff81d0fbf9d5a4d178e58ecc3bbee5ad6bf197f) · [Diagnosi precedente L04S2](https://github.com/AM1975MA/Test/blob/780a0d3c457323e79001f04bce6ac45ef0733ff9/research/perseo_20261124/et/l04s2/README.md) · [Williamson e Feng, ICML 2020, riferimento metodologico sull’importanza delle variabili](https://proceedings.mlr.press/v119/williamson20a.html). La stima e le bande qui riportate sono specifiche di Perseo.
