# L04P3 · Stabilità del segno quando cambiano i gruppi di ETF

**23 dicembre 2026 · Tenere il settore S su A2.** I gruppi cambiano spesso. Le reti dinamiche inibiscono troppi cambi corretti. Il veto circoscritto al rientro del gruppo (StopV3) riduce gli errori ma perde parte delle inversioni e si indebolisce sui titoli con scambi regolari. Nessuna modifica a UNICA, ORIG, F7, pesi o difese.

[Piano](https://github.com/AM1975MA/Test/blob/87cb6d4c0d4bae708cc1eff2e1b42ed447782053/research/perseo_20261124/et/l04p3/PIANO.md) · [Previsioni bloccate](https://github.com/AM1975MA/Test/commit/a6e40f25c9bcf0dc680450b922ead13cecdbd974) · [Analisi successiva dichiarata](https://github.com/AM1975MA/Test/blob/b896af563eff458166942ed68b990d716377e361/research/perseo_20261124/et/l04p3/CONTROLLO.md) · [Controllo](audit.txt) · [Replica e dati](RIPRODUZIONE.md)

## 1. I gruppi cambiano, ma la loro evoluzione migliora il segno?

Per ogni data e area ricostruiamo tre matrici di correlazione su finestre consecutive di 40 sedute. Ogni ETF ha al più dieci vicini, con correlazione da 0,50 inclusa a 0,95 esclusa. Sulle ultime due finestre, tra gli strumenti osservabili in entrambe, sopravvive il 27,86% dei legami in TR (102.528 su 367.954), il 63,46% in USA e il 42,85% in EU. Conteggi direzionali ripetuti su 34 rinnovi. Le uscite includono spostamenti di rango e oscillazioni di stima su finestre brevi. Non equivalgono a rotture economiche. [Matrici sintetizzate per data](graphs.csv).

Sul decile A2 di ampiezza prevista da L03, aggiungere dinamica e propagazione a B, la base con ticker, PCA, vicini contemporanei e rientro V3, cambia l'errore quadratico medio del rischio di inversione (Brier, più basso è meglio).

| Area | Casi attivi estremi | B | Dinamica D | Propagazione P | Completo DP | Archi invertiti DR | DP − B, banda 6 mesi |
|---|---:|---:|---:|---:|---:|---:|---:|
| TR | 1.468 | 0,2414 | 0,2440 | 0,2440 | 0,2468 | 0,2492 | +0,0054 [−0,0042, +0,0148] |
| USA | 126 | 0,2439 | 0,2444 | 0,2483 | 0,2489 | 0,2438 | +0,0050 [−0,0095, +0,0217] |
| EU | 150 | 0,2311 | 0,2177 | 0,2384 | 0,2230 | 0,2195 | −0,0080 [−0,0276, +0,0163] |

Nessuna area dimostra un vantaggio incrementale stabile. In EU D da sola ottiene un errore minore del modello completo. DR inverte il verso dei legami temporali. L'orientamento originale non è indispensabile per il risultato EU. [Brier](brier.csv)

## 2. Gli anticipatori si propagano?

Il segno di riferimento è quello dell'ultimo estremo concluso. Il gruppo di anticipatori deriva dalle asimmetrie a 1 e 5 sedute. Con anticipatori contrari e vicini contemporanei concordi fra d−20 e d−11, seguiti da vicini contemporanei contrari negli ultimi dieci giorni, TR A2 mostra 25 inversioni estreme su 168 casi valutabili. A parità di mese e segno precedente il divario rispetto al resto è −13,43 punti, banda di sei mesi da −28,52 a +0,55.

**Indizio locale di minore rischio.** Se la seconda condizione riguarda invece il movimento dei vicini entrati fra le prime due finestre, il rapporto è 12/89 contro 612/2.039 fuori evento. Il divario appaiato è −16,38 punti su 21 mesi confrontabili, bande corrette su nove eventi [−30,78, −3,71] a tre mesi e [−30,89, −6,43] a sei. Includiamo anche esiti piccoli. Limitandosi a esiti estremi restano 12 inversioni su 52 e la banda attraversa zero. Sui soli casi di regolarità estesa alla data corrente sono 3/39. USA ed EU offrono appena cinque mesi confrontabili ciascuno, 4/12 e 5/13. Il segnale può identificare movimenti più piccoli. Non basta per scegliere il verso e non prova un nesso causale. [Nove eventi](patterns.csv) · [Scambi e vicini](waves.csv)

## 3. Che cosa protegge davvero il filtro?

S è la previsione del settore. V3 mantiene l'ultimo verso realizzato quando la media dei gruppi prima lo contrasta per venti sedute e poi torna concorde nelle successive venti, misurate come medie per blocco. StopV3 applica quel veto solo se S aveva ragione e ora vuole cambiare. DP interviene nella stessa situazione di partenza anche fuori da V3 e accetta il cambio solo con probabilità almeno pari a 2/3. Sbagliare un cambio pesa il doppio di perdere un'inversione. Il rapporto 2 a 1 è un'ipotesi di ricerca.

| A2 | Metodo | Accuratezza bilanciata | Falsi | Dannosi | Recuperi | Inversioni esatte | Panieri entro i quattro margini |
|---|---|---:|---:|---:|---:|---:|---:|
| TR | S | 59,89% | 325 | 148 | 177 | 146/584 | — |
| TR | V3 | 59,65% | 331 | 71 | 260 | 137/584 | 12/90 |
| TR | DP | 59,65% | 266 | 38 | 228 | 62/584 | 0/90 |
| TR | StopV3 | 60,35% | 278 | 72 | 206 | 128/584 | 81/90 |
| USA | S | 47,01% | 21 | 10 | 11 | 6/54 | — |
| USA | DP | 48,15% | 19 | 7 | 12 | 0/54 | 2/90 |
| USA | StopV3 | 46,96% | 19 | 9 | 10 | 4/54 | 18/90 |
| EU | S | 56,25% | 29 | 18 | 11 | 16/60 | — |
| EU | DP | 59,59% | 15 | 2 | 13 | 15/60 | 67/90 |
| EU | StopV3 | 56,41% | 24 | 12 | 12 | 16/60 | 83/90 |

I falsi sono cambi di previsione su un segno rimasto uguale (852, 72 e 74 casi). Comprendono sia errori introdotti sia errori corretti. Le inversioni esatte richiedono entrambi i versi corretti. I panieri si sovrappongono. I conteggi per paniere usano stime puntuali. Nessun mercato supera con DP le bande simultanee e le omissioni annuali sui quattro criteri. Su TR la perdita di inversioni esatte di DP è 14,38 punti, con banda a sei mesi da −21,48 a −6,11. Il margine ammesso era −5. DP blocca 469 dei 490 cambi valutabili dal filtro su TR A2, quasi come il veto indiscriminato. Fra i 21 ammessi soltanto 9 finiscono in un estremo, 4 dei quali invertono. [Risultati](summary.csv) · [Panieri](baskets.csv) · [Bande](bands.csv) · [Soglie](calibration.csv)

### Separare l'effetto di oggi dalla storia del modello

Considerando gli stessi 895 casi TR in cui S aveva ragione, ci sono 558 prosecuzioni e 337 inversioni. Passando da S a DP, i danni scendono da 148 a 20 e le inversioni riconosciute da 146 a 19. Si evitano 128 danni per 127 inversioni perse. A pesi uguali si guadagna **un solo caso**. Con StopV3 i danni scendono a 72 e le inversioni riconosciute a 95. Si evitano 76 danni per 51 inversioni perse. La perdita a pesi uguali scende da 339 a 314 e a peso doppio da 487 a 386. A pesi uguali la differenza di StopV3 è −2,79 punti per cento casi, banda esplorativa a sei mesi [−9,23, +2,70]. Sugli stessi 294 errori iniziali di S a verso stabile, StopV3 e DP ne correggono 177 come S, V3 ne corregge 220. Il vantaggio nei recuperi con storia propria dipende anche dagli errori di partenza. [Confronti](origins.csv) · [Costi ipotetici](loss.csv)

### Limite decisivo di StopV3

Dopo le prime misure abbiamo approfondito StopV3. In TR A2, su 1.079 coppie con scambi propri regolari in entrambi i mesi, i falsi passano da 229 a 221, le inversioni esatte da 121 a 84 e il secondo segno corretto da 693 a 684. Le altre 357 coppie producono 39 dei 47 falsi evitati. Richiedendo regolarità anche ai vicini restano 165 coppie, falsi 26→31, danni 6→6 ed esatte 23→13. Il campione è piccolo. Il criterio non misura direttamente gli spread. Senza sovrapposizioni temporali i falsi calano da 285 a 238 e le esatte da 135 a 117. Nelle tre annate i falsi scendono da 70 a 59, da 75 a 61 e da 180 a 158. La banda a sei mesi sul tasso di danni è [−15,93, −3,66] punti, sui falsi [−13,95, +3,54] e sulle esatte [−9,88, +4,88]. [Regolarità](liquidity.csv) · [Anni](annual.csv) · [Finestre disgiunte](disjoint.csv) · [Bande aggiuntive](v3bands.csv)

### Copertura, catalogo e decisione

Su TR A2 gli esiti EQ17 a previsioni ferme aumentano da 3.961 a 4.199 su 4.661 (240 recuperi, 2 perdite). Restano 462 esiti assenti. Falsi e inversioni esatte sono rispettivamente 367 e 188 per S, 300 e 99 per DP, 318 e 173 per StopV3. Con regolarità estesa restano 188 coppie e il confronto S→StopV3 è 26→31 falsi e 24→14 esatte. I dati rettificati non entrano nella previsione. [Copertura](quality.csv)

Su catalogo TR completo StopV3 passa da 54,79 a 55,33% di accuratezza, da 1.624 a 1.337 falsi e da 436 a 418 esatte. Nei 90 panieri TR a catalogo, i quattro margini puntuali tengono in 90 casi per StopV3 e zero per DP. In USA StopV3 riduce i falsi da 102 a 90 e le esatte da 47 a 33. In EU da 151 a 139 e da 90 a 85. Solo cinque coppie estreme TR in F7. Nessuna estrapolazione a rendimento o portafoglio.

**Decisione di ricerca.** Archiviare DP a questa soglia. Tenere StopV3 sotto osservazione. Per riaprire, verificare su nuove date e composizioni dell'epoca se il beneficio sopravvive al controllo di qualità dei prezzi, con liquidità documentata e previsione precedente comune. Prima di ulteriori filtri occorre distinguere probabilità di un movimento estremo e probabilità del verso condizionata all'estremo.
