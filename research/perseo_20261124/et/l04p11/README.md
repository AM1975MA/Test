# L04P11 · Quanto conta il singolo ETF?

**Su TR il residuo offre un indizio debole sulla direzione relativa. Non basta per migliorare la previsione degli estremi assoluti di L04P10.** A parità di allarmi, aggiungere il residuo alla combinazione di mercato e gruppo recupera 98 direzioni corrette. Il sistema completo ne individua comunque 1.141 in meno del riferimento originale.

24 dicembre 2026 · [Piano registrato](https://github.com/AM1975MA/Test/blob/f1866ee3bffecaba605a3ea76c7170cc666e49a7/research/perseo_20261124/et/l04p11/PIANO.md) · [Pesi e previsioni congelate](https://github.com/AM1975MA/Test/commit/e085d91a9931a183c94028aa3fb5d6e458b86c4b) · [Metodo e replica](https://github.com/AM1975MA/Test/blob/1084001d5c7a25673834bfaa81aef41526ad9fc3/research/perseo_20261124/et/l04p11/METODO.md)

## 1. L’ETF farà meglio del suo gruppo?

Se un ETF sale del 4% e il suo gruppo del 5%, il suo segno assoluto è positivo e quello residuo è negativo. Per ogni ETF abbiamo separato il rendimento del mercato, lo scarto del gruppo dal mercato e il rendimento del titolo rispetto al gruppo. Il titolo è escluso da entrambe le medie.

| Area | BA mercato | BA gruppo relativo | BA residuo | AUC residuo | Brier residuo |
|---|---:|---:|---:|---:|---:|
| TR | 50,00% | 55,80% | 51,59% | 0,525 | 0,2497 |
| USA | 50,00% | 57,19% | 50,23% | 0,493 | 0,2496 |
| EU | 51,41% | 54,07% | 47,48% | 0,477 | 0,2524 |

La BA è la media della quota di rialzi e della quota di ribassi riconosciuti per ciascuna componente. Un modello che risponde sempre con il segno prevalente ottiene il 50%. L’AUC misura quanto bene la rete ordina, nello stesso mese, un ETF che supererà il gruppo rispetto a uno che resterà indietro. Il riferimento casuale è 0,5. Nel Brier binario un valore più basso è migliore. Una previsione costante del 50% dà 0,25.

**TR.** L’AUC residua è 0,525. L’intervallo simultaneo va da 0,495 a 0,552 con blocchi trimestrali e da 0,501 a 0,550 con blocchi semestrali. Solo il secondo esclude 0,5. L’AUC scende da 0,545 nel 2024 a 0,518 nel 2025 e 0,510 nei primi dieci mesi del 2026. Limitando il calcolo ai 36.440 casi con gruppo valido sale a 0,537. Sulle date distanziate di almeno venti sedute è 0,527.

Il Brier residuo TR della rete completa è 0,24972, contro 0,25043 usando solo la storia del titolo, 0,25044 con il contesto locale e 0,25013 mescolando i segni fra titoli nella stessa giornata di training. Nessuno di questi vantaggi supera i criteri di stabilità. La perdita di addestramento scende da circa 0,694 a 0,679 in entrambe le inizializzazioni, con 7.299 aggiornamenti per ciascuna. L’evidenza fuori campione resta insufficiente.

## 2. Il residuo aiuta a prevedere un rialzo o un ribasso estremo?

Sono stati mantenuti esattamente gli allarmi di L04P10, compresi quelli errati. Un estremo è un rendimento di almeno il 3% in valore assoluto dall’apertura alla ventesima chiusura. La tabella mostra la quota di tutti gli estremi reali segnalati nella direzione giusta. Ogni mese pesa uno, ripartito tra gli esiti validi.

| Area | P10 originale | B ricalibrata | B + mercato e gruppo | B + mercato, gruppo e residuo |
|---|---:|---:|---:|---:|
| TR | 41,40% | 35,21% | 31,57% | 32,20% |
| USA | 33,31% | 42,48% | 36,87% | 38,57% |
| EU | 27,72% | 26,12% | 29,18% | 29,13% |

**TR.** Ricalibrare il segnale di P10 e scegliere una nuova soglia interna costa 6,19 punti di richiamo. Aggiungere mercato e gruppo ne costa altri 3,65. Il residuo recupera 0,63 punti, con intervallo esplorativo da −1,12 a +3,36 punti a blocchi semestrali. Il Brier del segno assoluto peggiora da 0,23217 senza residuo a 0,23295 con residuo. P10 aveva 0,22134. Il calo complessivo di 9,20 punti rispetto a P10 è confermato da entrambi i controlli a blocchi. A sei mesi la banda simultanea va da −16,02 a −1,33 punti. Il calo precede l’aggiunta di R.

| Su 12.957 estremi TR | P10 | Senza residuo | Con residuo |
|---|---:|---:|---:|
| Segno corretto | 5.532 | 4.293 | 4.391 |
| Segno opposto | 3.517 | 4.756 | 4.658 |
| Estremi persi | 3.908 | 3.908 | 3.908 |
| Precisione con segno sugli allarmi | 31,65% | 24,13% | 24,61% |

I conteggi sono grezzi. Le percentuali sono ponderate per mese. Altri 8.708 allarmi riguardano esiti centrali in tutte le varianti TR. Sul decile A2 di TR il richiamo passa dal 54,33% di P10 al 46,04% completo. Sulle date distanziate passa dal 41,37% al 31,71%.

**USA.** Il sistema completo supera P10 di 5,27 punti di richiamo, ma la sola ricalibrazione di B ottiene un risultato migliore. L’aggiunta di R alla combinazione con mercato e gruppo vale +1,70 punti. Il Brier completo è 0,23662 contro 0,23255 di P10.

**EU.** Il sistema completo guadagna 1,42 punti rispetto a P10. Il confronto che isola R segna −0,05 punti. Il Brier completo è 0,23388 contro 0,23342 senza R. Il miglioramento rispetto a P10 è già presente prima di introdurre il residuo.

## 3. Dove resta un segnale da verificare

L’AUC del gruppo rispetto al mercato è 0,579 TR, 0,600 USA e 0,519 EU. È il risultato descrittivo più interessante per TR e USA. Su TR il controllo a blocchi di tre mesi include 0,5. Il gruppo è una media di vicini storici diversa per ogni ETF. Non è un settore ufficiale e molti gruppi condividono gli stessi strumenti.

Una verifica secondaria sui movimenti residui più ampi dà questi risultati. La selezione per ampiezza usa gli esiti realizzati e serve solo per diagnosi. Prima dell’apertura non è noto quali ETF avranno uno scarto così grande.

| Area | AUC su tutti gli scarti | AUC con scarto ≥1 punto | AUC con scarto ≥3 punti | Casi ad almeno 3 punti |
|---|---:|---:|---:|---:|
| TR | 0,525 | 0,539 | 0,543 | 2.842 |
| USA | 0,493 | 0,519 | 0,552 | 557 |
| EU | 0,477 | 0,447 | 0,437 | 505 |

Il confronto aggiuntivo tra i richiami con e senza R e i controlli sulla componente di gruppo sono esplorativi. I sei contrasti aggiuntivi usano una correzione separata dalle otto verifiche del piano. Le differenze di calibrazione contano. Il coefficiente di B nella combinazione completa è negativo in 11 rinnovi su 34 su TR, zero negli USA e tutti e 34 in EU. Un coefficiente negativo in una combinazione stimata su mesi passati non autorizza a invertire automaticamente un segnale.

## 4. Copertura, stabilità e decisione

| Area | Ticker previsti | Previsioni | Esiti validi | Gruppo valido | Estremi assoluti |
|---|---:|---:|---:|---:|---:|
| TR | 1.740 | 47.450 | 37.456 | 36.440 | 12.957 |
| USA | 76 | 2.584 | 2.584 | 2.482 | 1.177 |
| EU | 157 | 5.054 | 4.660 | 4.618 | 1.584 |

Le reti usano 2.296.942 esempi giornalieri finali per il residuo. Ogni gruppo include fino a otto ETF correlati nei 120 giorni precedenti. Con meno di tre vicini validi il riferimento diventa il mercato. I periodi di addestramento si sovrappongono. Lo storico prima di aprile 2022 è ricostruito e può risentire della sopravvivenza dei fondi. Sono stati eseguiti 36 addestramenti con 52 epoche cumulative, 34 verifiche esterne mensili per area da gennaio 2024 a ottobre 2026 e una selezione interna limitata agli esiti già chiusi.

Su 90 panieri per area, 83 TR, 21 USA e nessuno EU mostrano contemporaneamente i cinque margini puntuali favorevoli sul residuo. **In nessun paniere delle tre aree** si verificano insieme un Brier del segno assoluto migliore di P10 e della variante senza R e un richiamo migliore di P10. I panieri riusano previsioni fisse e non danno 90 conferme indipendenti.

La replica ha verificato 1.224 scelte interne, 156 riepiloghi e 1.973 righe per ticker e area. Sui 36 modelli si sono ricostruite le previsioni dell’ultimo rinnovo. I controlli delle correlazioni hanno coperto 1.713 righe di vicini dal solo storico disponibile.

**Decisione.** Non sostituire L04P10 con la combinazione completa. Mantenere invariati S, F7 e UNICA. Se si riapre questa ipotesi, distinguere su nuove date la capacità di ordinare i gruppi dalla capacità di prevedere lo scarto individuale. Fissare prima la calibrazione del segnale di partenza e verificare se R apporta un guadagno incrementale.