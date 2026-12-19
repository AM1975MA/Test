# Perseo · ET162 A–E · 19 dicembre 2026

**Sospendere l'ottimizzazione del segno a cinque sedute con questi dati.** La scomposizione spiega una parte del movimento osservato, ma nessun mercato supera il criterio fissato prima del test. Nessuna promozione. UNICA e gli altri layer restano congelati.

[Protocollo](https://github.com/AM1975MA/Test/blob/8357197b3d36533422cbcbad08d342fa19116470/docs/perseo/esperimenti/2026-12-19_ET162ABCDE_v1.md) · [Impronte prima della misura](https://github.com/AM1975MA/Test/blob/d08c2450f520acbac31154c577f6572f4037471f/research/perseo_20261124/et/et162/locked.sha256)

## Giudizio sulla strategia

Il [bilancio ET155](https://chatgpt.com/library?file_id=libfile_fde3_f-3d6eca84c3f08191957a479bfd452899_549d1bce98388191a0aeb13709c4eff9&account_id=personal) riporta per UNICA D2 su 58 mesi CAGR storici del 50,30% USA, 24,36% Europa e 43,69% TR. Tre mesi spiegano rispettivamente il 31,6%, 30,9% e 45,1% della crescita logaritmica. Sono simulazioni precedenti. ET162 lascia invariato il conto. Il loro rendimento da solo non identifica l'effetto della selezione rispetto a esposizione, rischio e periodo.

[ET137C](https://github.com/AM1975MA/Test/blob/6bd9dee05251e82d5e0fde2a589ddf0a8eaa8a23/research/perseo_20261124/et/et137/c/README.md) trova in TR un saldo di rialzi meno ribassi relativi superiore di 7,13 ogni 100 selezioni rispetto a dieci casuali. Con confronti condizionati per rischio la copertura massima è 50,9% a fronte dell'80% richiesto. Una rosa utile e l'ordine dei primi titoli sono ipotesi distinte. La conferma richiede date nuove, stessi vincoli, costi, liquidità ed esposizione comparabili, dati di ammissibilità verificati alla data. Nessuna conclusione di imprevedibilità universale.

## A · Che cosa si muove insieme

Y è la media dei cinque log rapporti fra chiusure successive e apertura d'ingresso. M è la media di Y fra gli ETF con esito disponibile della stessa data e paniere. Si misura la quota di varianza di Y spiegata dalla variazione di M tra giorni, pesata per numero di ETF validi. È una descrizione a posteriori. M non è un indice di mercato indipendente e include ciascun ETF osservato. Il complemento include anche fattori settoriali, altri movimenti condivisi e rumore.

| Paniere | Giorni | ETF distinti | Segnali | Esiti a 5 | Quota comune |
|---|---:|---:|---:|---:|---:|
| USA | 689 | 72 | 48.919 | 48.919 | 22,11% |
| Europa | 697 | 124 | 72.634 | 71.123 | 46,74% |
| TR | 698 | 1.302 | 644.080 | 609.391 | 31,57% |

Gennaio 2024–settembre 2026. Tutti gli idonei P01, nessuna coppia. 729.433 esiti su 765.633 segnali. Ottobre 2026 separato con 26.938 ulteriori esiti a cinque sedute. Prezzi e condizioni ET161, mancanze concentrate in TR. Le origini si sovrappongono e gli ETF possono appartenere a più panieri. Le numerosità non equivalgono a prove indipendenti.

## B–C · Mercato e residuo

Per ogni ETF e data si stima beta sulle precedenti 63 origini i cui cinque prezzi di chiusura sono già disponibili prima dell'ingresso. Regressione con intercetta, pendenza limitata a ±3. Con meno di 42 osservazioni o varianza trascurabile si usa 1 (66 segnali USA, 3.410 EU, 64.212 TR). La finestra serve a misurare il beta corrente. Il training conserva lo storico dal 2022.

Una regressione giornaliera per paniere prevede M dalle mediane dei sei indicatori di ET161. Un secondo modello prevede il residuo Y meno beta per M dagli indicatori individuali e dal beta. Le sei variabili sono rendimenti a 5, 21, 63 sedute, volatilità a 21, drawdown a 63 e area passata a 21. Solo dati fino alla chiusura precedente. Boosting ET161, 40 iterazioni, 7 foglie, minimo 40, tasso 0,06 e L2 pari a 1. Imputazione e normalizzazione dal training. Aggiornamento mensile cumulativo con esiti già maturi. Verificate 306 finestre su tre mercati, tre regressioni inclusa quella di controllo a beta unitario e 34 aggiornamenti. Verificate separatamente 1.500 stime di beta.

| Accuratezza bilanciata | USA | EU | TR |
|---|---:|---:|---:|
| M, una osservazione per giorno | 47,56% | 45,71% | 49,12% |
| Residuo individuale | 49,76% | 49,96% | 49,39% |
| ET161 diretto | 47,32% | 50,82% | 48,44% |
| Ricomposto con beta fisso 1 | 49,26% | 48,57% | 48,75% |
| Ricomposto con beta stimato | 49,42% | 47,68% | 49,12% |

## D · Una previsione individuale

Si sommano il prodotto di beta per la stima di M e la stima del residuo. Si prevede segno positivo sopra zero. Il criterio richiedeva che l'accuratezza bilanciata superasse sia ET161 sia il 50% nello stesso mercato. Differenze in punti percentuali con intervalli simultanei al 95%, bootstrap circolare di 42 sedute intere, 5.000 repliche, correzione Bonferroni su sei confronti.

| Mercato | Scarto da ET161 | Scarto dal 50% |
|---|---|---|
| USA | +2,11 [−1,10 a +5,74] | −0,58 [−3,16 a +2,62] |
| EU | −3,14 [−8,51 a +1,19] | −2,32 [−6,27 a +1,61] |
| TR | +0,68 [−2,73 a +3,47] | −0,88 [−3,37 a +2,07] |

Tutti gli intervalli includono zero. Rispetto alla media storica cumulativa dell'integrale, l'errore quadratico medio del ricomposto aumenta del 2,55%, 11,79% e 3,05%. Anche i modelli delle singole componenti hanno errore quadratico superiore alle rispettive medie storiche. La sola difficoltà della componente comune non spiega il problema.

## E · Errori, stabilità e durata

| Paniere | Falsi positivi ET161 → ET162 | Rialzi mancati ET161 → ET162 | Accuratezza ai rinnovi | Altri giorni |
|---|---:|---:|---:|---:|
| USA | 12.096 → 9.602 | 13.500 → 15.489 | 44,52% | 49,63% |
| EU | 5.050 → 8.503 | 31.724 → 30.116 | 42,08% | 47,95% |
| TR | 63.764 → 106.391 | 265.452 → 210.328 | 54,35% | 48,87% |

Le accuratezze sono bilanciate. TR ai rinnovi è una diagnosi esplorativa su 33 date. Il risultato annuale del ricomposto su tutte le date TR scende dal 51,25% del 2024 al 49,16% del 2025 e al 47,50% fino a settembre 2026. In ottobre, separatamente, USA 50,91%, EU 46,41%, TR 48,17%.

Scarto medio del rendimento del 10% con stima più alta rispetto al paniere riponderato per decili di volatilità pregressa, dati mancanti in fascia distinta. Selezione prima degli esiti, senza sostituire i mancanti, stessi ETF seguiti fino alla ventesima seduta. Punti percentuali lordi per blocco, peso uguale alle date.

| Mercato | 1–5 | 6–10 | 11–15 | 16–20 |
|---|---:|---:|---:|---:|
| USA | +0,023 | −0,010 | −0,083 | +0,064 |
| EU | −0,017 | −0,031 | −0,021 | −0,009 |
| TR | +0,028 | −0,078 | −0,040 | +0,005 |

In TR 12 date su 698 non hanno alcun selezionato con percorso completo a 20. Sono omesse solo in questa diagnosi. Non sono state trattate come rendimento nullo. Comparazioni di calendario e durata esplorative. Storico già usato e nessuna nuova validazione indipendente.

**Ripresa.** Fermare le varianti direzionali basate sugli stessi sei input. Dare priorità alla verifica prospettica già prevista di UNICA, E14 e solo Freno contro controlli a pari rischio ed esposizione. Verificare prima P01 e disponibilità storica. Riavviare la ricerca direzionale solo con nuova informazione o evidenza indipendente.

## Replica

Dalla directory superiore eseguire bash et162/replica.sh per rigenerare le tabelle principali dagli NPZ. Per il training e i controlli contro ET161 servono gli input elencati in inputs.sha256 e l'opzione full. In p le colonne sono indicate da models. joint è il ricomposto, unit usa beta uno, stable la media storica di M con residuo appreso, factor il solo beta per M previsto. mp e sp sono previsioni, M e Y sono esiti. R conserva i rendimenti cumulati alle chiusure 5, 10, 15, 20. scores.csv contiene i sottogruppi, parts.csv le componenti, segments.csv le finestre, intervals.csv i confronti primari e secondari. I CSV sono in frazioni.
