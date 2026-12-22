# L04S1 · Il segno degli estremi a 20 sedute

22 dicembre 2026 · Chat ETF «Matematica predittiva causale». [Piano prima del test](https://github.com/AM1975MA/Test/blob/249d2e89a87333b5a5da19a20f37e608faee62e3/research/perseo_20261124/et/l04s1/PIANO.md) · [Previsioni congelate](https://github.com/AM1975MA/Test/commit/3f232f3d9d3ed078813f4aee5a55b20dbcae3776) · [Ricerca SciSpace](RICERCA.md) · [Controlli e replica](RIPRODUZIONE.md).

**Scarto B per il segno.** Il modello che distingue tre fasce di ampiezza fallisce tutti e quattro i criteri su Trade Republic. Fra le alternative misurate a 20 sedute, il segnale più utile sul catalogo TR rimane la previsione del residuo individuale R già prodotta da ET172. Sui titolari F7 l’evidenza è insufficiente. Preservare ORIG, F7 e UNICA. Nessun ordine e nessun nuovo calcolo di CAGR. EQ09 resta separato.

## 1 · Il residuo regge nel tempo?

Si prevede il segno del rendimento totale di ogni ETF dalla prossima apertura alla chiusura della ventesima seduta. «Estremo» indica un rendimento semplice di almeno il 3% in valore assoluto. Con R si usa il segno della componente individuale prevista, dopo aver stimato mercato e gruppo. Con G+R si aggiunge la componente di gruppo. Le percentuali sono accuratezze bilanciate, cioè la media delle quote di rialzi e ribassi riconosciuti.

| Periodo TR | R | G+R | B |
|:--|--:|--:|--:|
| 2024 | 57,18% | 56,47% | 43,98% |
| 2025 | 52,80% | 51,59% | 45,89% |
| 2026 fino a ottobre | 54,34% | 52,82% | 50,46% |
| Intero storico di verifica | **54,93%** | **53,66%** | **45,89%** |
| Mesi sopra il 50% | 27/34 | 26/34 | 24/34 |

Ogni giorno informativo ha peso uguale, ripartito fra famiglie e poi fra linee valide. Su 279.379 estremi TR in 709 giornate, R riconosce il 47,60% dei rialzi e il 62,26% dei ribassi. La replica con un voto per riga restituisce esattamente ET172, 54,68% per R e 53,86% per G+R. La differenza fra 54,68% e 54,93% è dovuta ai pesi. Il minimo mensile di R è 39,85% nel piano di marzo 2025, il massimo 72,31%. La frequenza dei mesi favorevoli e il risultato aggregato divergono per B perché si aggregano separatamente le due classi e la prevalenza dei rialzi cambia nel tempo.

## 2 · Quale metodo distingue i due versi?

| Modello TR · estremi a 20 sedute | Rialzi riconosciuti | Ribassi riconosciuti | Bilanciata | Brier |
|:--|--:|--:|--:|--:|
| R · segno del residuo | 47,60% | 62,26% | 54,93% | — |
| G+R · gruppo e residuo | 47,17% | 60,15% | 53,66% | — |
| A · probit diretto | 81,81% | 9,84% | 45,83% | 0,24761 |
| B · ampiezza e segno | 78,39% | 13,39% | 45,89% | 0,24953 |
| C · logit ordinato | 76,84% | 12,48% | 44,66% | 0,25702 |
| Frequenza storica | 95,94% | 1,26% | 48,60% | **0,23722** |
| Costante 50% | — | — | 50,00% | 0,25000 |

Un Brier inferiore indica probabilità più vicine agli esiti. R e G+R sono punteggi con segno e non producono direttamente probabilità. La frequenza storica è il controllo più preciso fra questi per Brier ma trascura quasi tutti i ribassi. Nel 2026 B intercetta solo il 2,98% dei ribassi ponderati. Sulle righe individuali dell’intero periodo intercetta 8.291 ribassi su 89.890, pari al 9,22%. Le percentuali grezze e quelle pesate rispondono a domande diverse.

Nel confronto probabilistico secondario, togliendo il mercato ad A il Brier migliora da 0,24761 a 0,23825 e la bilanciata sale al 49,20%. A con solo R e volatilità ottiene 0,23838 e 48,40%. Nessuna supera la frequenza su TR20.

## 3 · Orizzonte e trasferibilità

| Accuratezza bilanciata sugli estremi | 5 sedute | 10 sedute | 20 sedute |
|:--|--:|--:|--:|
| TR · R | 52,46% | 53,92% | 54,93% |
| TR · B | 50,86% | 48,26% | 45,89% |
| EU · R | 49,65% | 50,19% | 51,12% |
| EU · B | 50,07% | 50,14% | 51,42% |
| USA · R | 50,95% | 52,69% | 52,34% |
| USA · B | 50,80% | 51,15% | 49,24% |

Lo stesso 3% seleziona eventi differenti alle tre scadenze. Risultati sui cataloghi completi idonei, senza ricalcolo dei 90 portafogli. I dati TR a 20 sedute comprendono 1.002.926 previsioni, 784.004 percorsi osservabili e 783.254 rendimenti diversi da zero. I percorsi senza negoziazione completa o oltre fine serie possono generare selezione.

## 4 · Verdetto statistico e limiti

Per B su TR20, margini positivi favoriscono la candidatura. Intervalli bootstrap simultanei sui quattro confronti a ciascuna lunghezza, 5.000 repliche di blocchi circolari di rinnovi. Per BA l’unità è il punto percentuale. Per gli altri è lo scarto di Brier.

| Controllo | Margine B | Banda 3 mesi | Banda 6 mesi |
|:--|--:|--:|--:|
| 50% fisso | +0,00047 | −0,02056 / +0,01737 | −0,01976 / +0,01678 |
| Frequenza | −0,01231 | −0,02846 / −0,00037 | −0,02639 / −0,00096 |
| A | −0,00192 | −0,00817 / +0,00545 | −0,00795 / +0,00477 |
| BA rispetto al 50% | −4,11 | −10,90 / +1,01 | −11,14 / +0,94 |

B perde contro la frequenza in tutti e tre gli anni. Tolti i tre mesi più favorevoli per ciascun confronto, tutti e quattro i margini sono negativi. B a 20 sedute ottiene il 50,23% con previsione di mercato positiva o nulla e il 44,98% con previsione negativa. Questi sono regimi previsti prima della seduta.

**Diagnosi successiva su R.** Con blocchi di tre mesi la fascia marginale al 95% di R sugli estremi TR è 52,52–57,61%, con sei mesi 52,61–57,44%. Rimane 53,55% omettendo tre mesi favorevoli e 55,04% usando una data ogni venti sedute. Su tutti i rendimenti TR diversi da zero la bilanciata scende a 52,71%. L’AUC giornaliera sugli estremi è 0,610 per R e 0,565 per B, a pari decile di volatilità 0,586 e 0,556. L’AUC misura l’ordinamento fra casi di segno opposto. Non rappresenta la percentuale di segni esatti. Questi controlli sono esplorativi, privi di correzione per la scelta successiva di R su dati già studiati.

## 5 · Quali segnali sarebbero stati disponibili prima?

| TR · R a 20 sedute | Eventi osservati | Bilanciata | Fascia marginale 95% a tre mesi |
|:--|--:|--:|--:|
| Estremi del catalogo | 279.379 | 54,93% | 52,52–57,61% |
| Estremi alla prima apertura del piano | 12.957 | 55,49% | 52,18–59,38% |
| Estremi nel decile di ampiezza prevista da B | 55.518 | 51,21% | 49,77–52,87% |
| Estremi dei titolari F7 al rinnovo | 46 | 48,48% | 36,43–58,49% |

Il decile di B viene scelto prima dell’esito e intercetta appena il 19,87% degli estremi TR. Fra questi B arriva al 44,74% di accuratezza bilanciata. Limitandosi al quinto più sicuro di quel decile, B risale al 47,67%, ma restano 11.404 estremi, solo il 4,08% del totale. Nel quinto più sicuro dell’intero universo B ottiene il 43,87%. Astensione insufficiente. Sul campione F7 si osservano 46 estremi in 31 date, distribuiti fra soli due titolari per piano. L’incertezza sul vantaggio operativo rimane ampia.

## Integrità e seguito

Le nove matrici ET172 sono riprodotte esattamente. Primo stadio cumulativo dal 2022, secondo stadio sui pronostici dal quarto piano del 2022, solo esiti conclusi prima di ogni rinnovo. 306 stime mercato–orizzonte–piano e 3.491.220 righe comprensive degli orizzonti. Fit su un massimo di 80 famiglie al giorno, punteggio sull’intero catalogo disponibile. Verifica indipendente dei tagli temporali e dei quattro confronti primari. Sui tagli campione, cancellando i dati successivi, scarto zero su 21.636 componenti del primo stadio e 59.499 valori del secondo. Composizione del catalogo retrospettiva e gruppi congelati restano limiti. Nessuna causalità economica dimostrata.

La prossima verifica proposta è registrare R prima delle decisioni su composizioni dell’epoca e date nuove, separando il catalogo dai candidati effettivi. Tenere traccia di tutti i ribassi mancati. Le informazioni clienti–fornitori richiedono dati storici separati. Nessun nuovo filtro automatico.

[Verifica del tempo](controllo_tempo.txt) · [Verifica statistica](controllo_score.txt) · [Intervalli](bands.csv) · [Serie per piano](months.csv) · [Segnali e copertura](coverage.csv) · [Diagnosi](diagnosi.csv) · [Residuo](residuo.csv).
