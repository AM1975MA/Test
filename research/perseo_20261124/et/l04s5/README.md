# L04S5 · Il filtro recupera errori, ma arriva tardi sulle inversioni

**Decisione del 23 dicembre 2026. Non integrare D.** Su TR, nel decile A2 di L03, il filtro bayesiano D corregge più errori e provoca meno cambi dannosi del settore S. Perde però 2,92 punti di accuratezza bilanciata e 10,27 punti di inversioni con entrambe le direzioni corrette. Il settore resta il controllo di ricerca. UNICA e i layer operativi restano invariati.

[Mandato e criteri iniziali](https://github.com/AM1975MA/Test/blob/c621599bb611cf3fd90c39e0fb30a0e5c6b22644/research/perseo_20261124/et/l04s5/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/ed6236d808e409798a5416a3ebc013e29de67e09) · [Verifica indipendente](audit.txt) · [Piano supplementare](https://github.com/AM1975MA/Test/commit/1c473a8c2d6901f435a372ebdef7a9cfe95f6efd) · [Replica](RIPRODUZIONE.md)

## 1. La previsione distingue tre situazioni?

La probabilità di prosecuzione riguarda un verso invariato già previsto correttamente dal settore. La probabilità di correzione riguarda un verso invariato previsto male dal settore al rinnovo precedente. L’inversione riguarda un cambio di verso reale, a prescindere dal segnale. La previsione è condizionata a due movimenti estremi consecutivi dello stesso codice. Il settore precedente è comune per il punteggio probabilistico. Le decisioni di ogni metodo hanno invece una propria storia.

Su TR 558 prosecuzioni, 584 inversioni, 294 errori da recuperare. In 1.346 coppie su 1.436 il verso precedente è già osservabile prima della decisione. In questi casi una delle due classi stabili è esclusa per costruzione. Il vero problema resta anticipare se il verso si ripeterà. Un cambio di previsione può essere utile anche a direzione invariata.

| Errore quadratico medio TR A2, meno è meglio | S | D |
|---|---:|---:|
| Prosecuzione | 0,15142 | 0,14765 |
| Inversione | 0,23980 | 0,23651 |
| Correzione | 0,09728 | 0,09845 |
| Brier totale | 0,48851 | 0,48262 |

Il vantaggio totale è incerto e cambia segno omettendo il 2025 (+0,01030). La componente correzione peggiora leggermente anche se D corregge più errori nelle decisioni. Probabilità e decisioni misurano cose diverse. Vedere [calibrazione per fascia](calibration.csv).

## 2. Meno cambi dannosi bastano per stabilizzare il segno?

| TR A2 | S | D |
|---|---:|---:|
| Accuratezza bilanciata sugli estremi | 59,89% | 56,97% |
| Richiamo rialzi / ribassi | 72,09% / 47,69% | 67,95% / 46,00% |
| Cambi di previsione su 3.753 coppie selezionate | 1.502 | 1.711 |
| Cambi a verso invariato su 852 | 325 | 415 |
| Di cui da corretto a errato | 148 | 95 |
| Di cui da errato a corretto | 177 | 320 |
| Recuperi sugli errori precedenti del metodo | 177/294 | 320/379 |
| Cambi segnalati sulle 584 inversioni | 224 | 259 |
| Entrambi i segni corretti sulle 584 inversioni | 146 | 86 |
| Cambi sulle inversioni con entrambi i segni errati | 78 | 173 |

D cambia più spesso e si trova più volte in errore all’inizio della coppia. Nelle inversioni crescono soprattutto i cambi in direzione opposta. Sul catalogo TR completo l’accuratezza bilanciata passa da 54,79% a 53,32%, le inversioni esatte da 436 a 163 su 1.909. Su F7 TR solo cinque coppie estreme.

**Diagnosi supplementare sulle stesse coppie.** Dopo i risultati principali, confronto il solo secondo segno e tengo uguale la condizione iniziale secondo S. [Conteggi](common.csv) e [bande descrittive](matched.csv). Le categorie sono note a posteriori.

| Condizione | Coppie | Corrette S | Corrette D | Differenza |
|---|---:|---:|---:|---:|
| Verso stabile, S iniziale corretto | 558 | 410 | 467 | +57 |
| Verso stabile, S iniziale errato | 294 | 177 | 231 | +54 |
| Inversione | 584 | 315 | 160 | −155 |
| Tutte | 1.436 | 902 | 858 | −44 |

D guadagna 111 previsioni corrette quando il verso resta stabile e ne perde 155 quando cambia. La differenza totale grezza di −3,06 punti ha banda a sei mesi da −12,59 a +9,56. Per le inversioni la perdita di 26,54 punti ha banda da −42,91 a −7,98. Escludendo le finestre sovrapposte, D centra il secondo segno di 145 inversioni su 562 contro 300 di S. L’accuratezza sul secondo segno ha campione e pesi diversi dalla BA.

## 3. Quanto aiuta la memoria adattiva?

Ogni mercato ha un proprio regime latente di persistenza, neutralità o inversione. A ogni rinnovo il filtro aggiorna la distribuzione con le coppie estreme del catalogo già chiuse. La probabilità di reset è fissata a 1/8 prima dei dati del mese. La probabilità a posteriori di reset dipende dalla verosimiglianza dei dati. L’età media attesa su TR è 4,99 rinnovi. [Cronologia](trace.csv). È una misura interna del modello, non una datazione osservata di regimi economici.

| Metodo TR A2 | BA | Cambi dannosi | Inversioni esatte |
|---|---:|---:|---:|
| Settore S | 59,89% | 148 | 146 |
| Miscela fissa M | 58,05% | 182 | 150 |
| Bayes cumulativo K | 56,23% | 22 | 43 |
| Bayes adattivo D | 56,97% | 95 | 86 |
| Zona H20 | 55,19% | 62 | 59 |
| Conferma debole W con residuo | 60,40% | 139 | 135 |
| Ultimo verso noto U, altrimenti S | 56,44% | 7 | 14 |

I reset aiutano rispetto a K sulle inversioni ma lasciano un ampio divario rispetto al settore. U mostra il rischio di premiare la sola persistenza. W rimane esplorativo come in L04S4.

## 4. Robustezza e trasferibilità

| A2 | BA S → D | Danni S → D | Inversioni esatte S → D | Brier S → D | Panieri entro cinque margini |
|---|---:|---:|---:|---:|---:|
| TR | 59,89 → 56,97% | 148 → 95 | 146 → 86 | 0,48851 → 0,48262 | 1/90 |
| USA | 47,01 → 54,62% | 10 → 8 | 6 → 10 | 0,51432 → 0,49972 | 60/90 |
| EU | 56,25 → 50,90% | 18 → 20 | 16 → 7 | 0,47710 → 0,50222 | 0/90 |

Nessun mercato supera tutte le verifiche. Solo il recupero dei propri errori supera entrambe le verifiche a blocchi su TR. Il margine di non inferiorità era −2 punti per BA e −5 per inversioni esatte e recuperi. Danni e Brier dovevano diminuire. [Bande a blocchi e anni esclusi](bands.csv). Su TR la differenza di BA è negativa in ciascuno dei tre anni e in tutti i 90 panieri. Sui 90 panieri TR la mediana delle differenze di BA è −2,78 punti. I 90 panieri per mercato sono sovrapposti. Gli USA superano i cinque margini puntuali sul decile, con sole 126 coppie. Sul catalogo USA intero BA 53,96% → 52,61%. I cataloghi completi dei 90 panieri non superano congiuntamente le soglie in nessuna delle tre aree.

## 5. Vincoli e ripresa

Walk-forward locale su 34 rinnovi P01 per area, gennaio 2024–ottobre 2026. Soglia ±3% su venti sedute. Il nuovo filtro parte dal prior a gennaio 2024 e usa le stime storiche di L04S3. Il controllo degli indici, la sostituzione di tutti gli esiti indisponibili e la replica indipendente delle 385.616 decisioni sono superati. Il calcolo dei punteggi non usa coppie con esiti mancanti. Su TR A2 4.661 righe, 3.961 rendimenti validi e 2.659 estremi. La disponibilità degli scambi nelle venti sedute condiziona la valutabilità. Questo può selezionare il campione. La cronologia non elimina i limiti degli universi ricostruiti, delle serie storiche riviste o del riuso dello stesso periodo. Nessuna inferenza di causalità economica o di rendimento netto.

Riaprire su date nuove e universi dell’epoca. Un’eventuale prova successiva dovrà stimare **prima** del rinnovo quando il segnale settoriale precedente era sbagliato e quando la persistenza è destinata a rompersi, con confronto contro S sugli stessi casi. Escludere qualsiasi selezione basata sulle tre classi realizzate.
