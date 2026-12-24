# L04P10 · Due reti migliorano la previsione del segno?

**Su TR il sistema riconosce il 41,40% degli estremi con il segno corretto, contro il 27,71% di L04P9.** Il vantaggio rimane se si conservano gli stessi allarmi. La rete specializzata sul segno non dimostra però un vantaggio affidabile rispetto ai controlli con segni mescolati e pesi iniziali. I risultati USA ed EU non confermano un miglioramento complessivo.

24 dicembre 2026 · [Piano registrato](https://github.com/AM1975MA/Test/blob/2db69be82e3efbf2fe82efa41c9a2c3966e92b27/research/perseo_20261124/et/l04p10/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/5582a8b1c641ee84b83495efb0048f152a8bb1bd) · [Metodo e replica](https://github.com/AM1975MA/Test/blob/2b8fa4923ccd138401aa2788073a386e680a30b4/research/perseo_20261124/et/l04p10/METODO.md)

## 1. Il segno sugli estremi reali

Per ogni ticker A stima la probabilità di un movimento di almeno il 3% in valore assoluto, dall’apertura alla ventesima chiusura. B impara il segno dai soli esempi estremi. Entrambe leggono tutti gli ETF del rinnovo nella stessa area. Il primo confronto considera ogni estremo realmente avvenuto, anche se il modello lo ha classificato come centrale.

| Area | Estremi | AUC segno P9 | AUC segno P10 | Brier segno P9 | Brier segno P10 |
|---|---:|---:|---:|---:|---:|
| TR | 12.957 | 0,531 | 0,600 | 0,2717 | 0,2213 |
| USA | 1.177 | 0,590 | 0,593 | 0,2215 | 0,2326 |
| EU | 1.584 | 0,362 | 0,449 | 0,2317 | 0,2379 |

L’AUC del segno misura quanto bene la rete ordina un rialzo rispetto a un ribasso nello stesso mese. Il riferimento casuale è 0,5. Si possono confrontare entrambi i lati in 34 mesi TR, 32 USA e 29 EU. Il Brier valuta l’errore della probabilità di rialzo in tutti i 34 mesi per area. Più basso è meglio. Le due misure rispondono a domande diverse.

**Su TR l’errore del segno diminuisce di 0,0503.** La riduzione supera i controlli previsti, con intervallo simultaneo da 0,0217 a 0,0788 a blocchi di sei mesi. L’AUC supera 0,5, ma il vantaggio di 0,0684 rispetto a P9 ha un intervallo da −0,0342 a +0,1776. Nel 2025 l’AUC scende da 0,578 a 0,534. Escludendo il 2024 il margine medio sui mesi residui è appena +0,0058. Negli USA il Brier peggiora. In EU l’AUC resta sotto 0,5 e il Brier peggiora.

## 2. Gli errori del sistema completo

Il richiamo con segno indica la quota di estremi reali segnalati nella direzione corretta. La precisione con segno indica la quota di allarmi che si rivelano estremi nella direzione prevista. Ogni data pesa uno, ripartito tra gli esiti valutabili del mese.

| Area e modello | Richiamo con segno | Segno opposto | Estremo perso | Precisione con segno | BA3 |
|---|---:|---:|---:|---:|---:|
| TR P9 | 27,71% | 38,01% | 34,28% | 22,20% | 44,17% |
| TR P10 | 41,40% | 26,81% | 31,79% | 31,65% | 50,98% |
| USA P9 | 39,08% | 40,19% | 20,73% | 28,68% | 44,57% |
| USA P10 | 33,31% | 44,27% | 22,43% | 25,36% | 42,59% |
| EU P9 | 24,40% | 17,99% | 57,61% | 25,27% | 39,56% |
| EU P10 | 27,72% | 34,08% | 38,21% | 18,59% | 40,05% |

**TR guadagna 13,69 punti di richiamo e 9,45 punti di precisione.** Entrambi i progressi resistono ai blocchi di tre e sei mesi e all’esclusione di ciascun anno. Il richiamo dei rialzi passa dal 20,54% al 38,12% e quello dei ribassi dal 44,19% al 48,94%. La BA3 è la media dei richiami delle tre classi, compreso il centro. L’AUC dell’evento TR passa invece da 0,764 a 0,754.

Su TR si contano 5.532 estremi con segno corretto contro 3.771, 3.517 con il segno sbagliato contro 4.952 e 3.908 persi contro 4.234. I falsi allarmi su esiti centrali crescono da 7.957 a 8.708. Questi sono conteggi grezzi. Gli errori riguardano il rendimento a 20 sedute, senza implicare un cambio di regime.

**A parità di allarmi P9**, sostituendo solo la scelta del lato con il punteggio compensato P10, il richiamo con segno TR sale dal 27,71% al 38,09%. Si guadagnano 1.349 direzioni corrette a parità di titoli e date segnalati. Lo stesso controllo scende dal 39,08% al 34,75% in USA e dal 24,40% al 19,68% in EU. Il maggior richiamo europeo del sistema completo deriva dalla diversa selezione degli allarmi.

## 3. Che cosa ha imparato B

La perdita di addestramento TR scende da 0,677 a 0,549 e da 0,709 a 0,467 nei due avvii. Il controllo che mescola i segni fra estremi della stessa seduta arriva a 0,530 e 0,446. La riduzione della perdita, da sola, può quindi essere fuorviante.

| Segno TR | AUC | Brier |
|---|---:|---:|
| P9 | 0,531 | 0,2717 |
| P10 | 0,600 | 0,2213 |
| P10 con segni mescolati | 0,537 | 0,2182 |
| Pesi iniziali | 0,618 | 0,2521 |
| Frequenza storica comune | 0,500 | 0,2183 |

La permutazione conserva la quota giornaliera di rialzi ed elimina l’associazione specifica tra ETF e segno quando entrambi i lati sono presenti. Il Brier del controllo è leggermente migliore su TR. L’ordinamento iniziale è già favorevole e l’addestramento non lo migliora in modo dimostrabile. **Nessuna area supera tutti i criteri prefissati sul segno.** Resta possibile che parte del vantaggio rifletta una migliore stima del movimento comune.

In un controllo esplorativo aggiunto dopo il confronto primario, la frequenza dei rialzi tra estremi nelle giornate di training già chiuse, con uguale peso per data e un conteggio iniziale per lato, ottiene Brier 0,2183 TR, 0,2219 USA e 0,2288 EU. Il valore è inferiore a P10 in tutte e tre le aree. Se a ogni ETF TR si assegna invece la media dei punteggi B di tutti i ticker del rinnovo, il Brier sale da 0,2213 a 0,2267. Il guadagno individuale di 0,0054 ha intervallo esplorativo da −0,0080 a +0,0195 a blocchi di sei mesi. I quattro confronti aggiuntivi sono separati dai sette del piano.

## 4. Campione e robustezza

| Area | Ticker previsti | Esempi finali A | Esempi finali B | Previsioni | Valutabili |
|---|---:|---:|---:|---:|---:|
| TR | 1.740 | 1.568.299 | 606.584 | 47.450 | 37.456 |
| USA | 76 | 375.944 | 171.289 | 2.584 | 2.584 |
| EU | 157 | 352.699 | 149.639 | 5.054 | 4.660 |

I 927.512 esempi di B sono un sottoinsieme dei 2.296.942 di A. Finestre giornaliere sovrapposte, 34 rinnovi esterni per area da gennaio 2024 a ottobre 2026, 18 addestramenti inclusi i controlli, 19 epoche cumulative al primo test e 52 all’ultimo. Gli esiti non verificabili restano esclusi dal punteggio. Il campione pre-aprile 2022 è ricostruito e può soffrire di distorsione da sopravvivenza. Lo storico è già stato esaminato.

Su TR il confronto su date distanziate di almeno 20 sedute conferma un richiamo con segno del 41,37% contro il 28,28%. Tutti i 90 panieri TR migliorano simultaneamente AUC del segno, Brier del segno, richiamo e precisione rispetto a P9. In USA ed EU succede in zero panieri su 90 per area. Sul decile A2 migliorano 87 panieri TR su 90 e il richiamo passa dal 47,43% al 54,33%. I panieri riutilizzano gli stessi segnali e si sovrappongono.

## 5. Decisione

Conservare P10 come candidato di ricerca per TR. S, F7 e UNICA restano invariati. Per verificare se le relazioni tra ETF predicono davvero il segno individuale, il prossimo confronto utile è con una previsione comune di area e una componente specifica per ETF, su nuove date. Mantenere anche il controllo a segni mescolati. Nessun uso operativo su questa base.

I controlli tecnici coprono 510 scelte interne, 42 serie di metriche, 1.973 righe per ticker e area e i 18 modelli finali. Le previsioni P9 sono quelle originali. Nel CSV privato le colonne Fixed9 mantengono gli allarmi P9 e adottano la direzione P10. Le colonne P9 e P10 descrivono i due sistemi completi.
