# Alfy · ALFY-01C | Ricostruzione degli storici per la ricerca

29 dicembre 2026 · [Piano iniziale](https://github.com/AM1975MA/Test/blob/c82c2cc24c240028df75d794c89d005a9337f1b6/research/perseo_20261124/et/alfy/c01/PIANO.md) · [Replica e campi](REPLICA.md) · [Esito](results/scope.json)

**Il paniere TR su Xetra ha candidati ogni seduta dal 4 febbraio 2020 al 2 novembre 2026.** Il vuoto di 211 sedute tra il 4 dicembre 2023 e il 1° ottobre 2024 scompare anche imponendo un doppio riscontro giornaliero alle riparazioni. La numerosità dipende dalle fonti. Per studiare la stabilità del segnale conviene tenere separati il campione esteso e quello più restrittivo.

TR indica gli ISIN del paniere di ricerca osservati sul mercato Xetra, anche prima del 2022. I conteggi non attestano disponibilità sul broker né prezzi eseguibili. Dati di avvio dal 2019, misure dal 2 gennaio 2020 al 2 novembre 2026. ADV21 ≥ 1.000.000 EUR su TR ed EU e USD su USA. Nessun prezzo interpolato e nessuna operazione simulata.

## 1. Chiusure recuperate

Una lacuna è una seduta senza chiusura positiva fra la prima e l'ultima chiusura positiva dello stesso strumento. Il perimetro originale è fissato da ALFY-01B. L'ultima colonna ricalcola gli estremi dopo i recuperi e comprende i residui precedenti. È una misura descrittiva, mai una regola di ammissione.

| Paniere | Lacune originali | Recuperate | Quota | Residue originali | Residue negli intervalli estesi |
|---|---:|---:|---:|---:|---:|
| TR | 4.489 | 3.995 | 89,0% | 494 | 6.002 |
| USA | 850 | 819 | 96,4% | 31 | 32.989 |
| EU | 6.495 | 4.083 | 62,9% | 2.412 | 20.179 |

TR è contenuto in EU. Le nuove osservazioni possono rivelare settimane senza copertura prima o dopo gli estremi iniziali. Non sommare le due colonne residue. Esaminare i [conteggi di controllo](results/audit.json), le [serie Xetra](results/EU_TR.json) e il [riepilogo USA](results/USA.json).

- Su Xetra sono cambiate 32.252 barre EU, di cui 30.734 TR. Il totale EU include 27.064 chiusure assenti, 5.123 volumi zero e 65 altre barre difettose. Restano 417.210 barre EU a volume zero e 1.329 difettose. Un volume nullo può indicare effettiva assenza di scambi.
- Negli USA sono state aggiunte o corrette 1.237.931 barre. Le estensioni oltre l'ultima osservazione originaria sono 1.234.236. Le altre sono 819 lacune interne e 2.876 barre difettose o senza volume. Il filtro di ricerca esclude 85.479 delle nuove barre. Il 22 settembre 2026 risultano recuperate 794 delle 795 chiusure mancanti. GRAG resta escluso per leva. La sola BSMV concentra 22 dei 31 casi residui.
- Le date con una chiusura recuperata possono ancora avere eventi societari incerti o non soddisfare i requisiti di liquidità. Nessuna deduzione automatica del rendimento totale.

## 2. Impatto sulla selezione TR

Per superare il controllo giornaliero servono scambi positivi in t, ADV21 sufficiente, 252 rendimenti utilizzabili, volatilità positiva a 21 sedute e riscontro anagrafico. Fra cloni con correlazione a 63 sedute sopra 0,98 si mantiene il maggiore ADV. Per TR la mediana giornaliera dopo i cloni passa da 66 a 85, per EU da 67 a 86. Le sedute vuote scendono rispettivamente da 251 e 37 a 23, tutte nella fase iniziale fino al 3 febbraio 2020. Su TR il 4, 5 e 6 dicembre 2023 restano 65, 67 e 73 candidati. Le [serie giornaliere](results/TR_days.csv) consentono il confronto puntuale.

I 948 casi TR sono segnalazioni pregresse di liquidità da ricontrollare. La prima misura richiede ADV e scambi positivi. La seconda aggiunge lo storico e l'anagrafica prima della deduplicazione. Le ultime due colonne contano ETF dopo la deduplicazione.

| Riparazioni ammesse nelle finestre TR | Liquide su 948 | Anche storico su 948 | Minimo nelle 211 sedute | Mediana nelle 211 sedute |
|---|---:|---:|---:|---:|
| Tutte quelle accettate | 896 | 807 | 58 | 80 |
| Esclusi i codici 6 e 7 | 805 | 720 | 50 | 73 |
| Solo doppio riscontro giornaliero | 270 | 206 | 19 | 24 |
| Nessuna correzione di prezzo o volume | 55 | 0 | 0 | 0 |

Il [controllo di sensibilità](results/TR_stress.csv) mantiene le anagrafiche aggiornate in tutti e quattro i casi. Esclude una finestra intera se uno dei suoi 21 o 253 prezzi dipende da una fonte esclusa. Le fonti possono condividere fornitori a monte. Nel campione esteso 52 casi falliscono già il controllo di liquidità e altri 89 falliscono quello storico. Questi conteggi non misurano il numero di acquisti o il loro profitto.

## 3. Fonti e riscontri

- [Deutsche Börse](https://www.cashmarket.deutsche-boerse.com/cash-en/Data-Tech/statistics/etf-etp-statistics) copre 83 mesi da dicembre 2019 a ottobre 2026, con 3.677 ISIN e 1.237 assenti dal pannello precedente. Le statistiche mensili confermano strumento, simbolo e valuta. Le osservazioni giornaliere vengono da altre fonti. I 57 file delle variazioni ESMA FIRDS coprono quattro interruzioni dei registri. Si escludono prudenzialmente gli ISIN interessati da variazioni fino al successivo registro completo.
- Incrocio di 1.800 serie originali Financial Times in archivio EQ17, dati [intraday Xetra](https://www.kaggle.com/datasets/laxmsun/xetra-stocks) per 79 sedute nel 2022 e 4.859 barre ARIVA su 101 strumenti. Scartate 72 pagine per sede diversa. Dei 77 ISIN cessati senza quotazioni nel precedente controllo, 72 compaiono nei registri mensili e 50 hanno scambi osservati prima della cessazione nell'estratto intraday. Resta ignoto il prezzo finale di liquidazione.
- [Archivio USA](https://huggingface.co/datasets/siddharthmb/stocks-ohlcv/tree/main) fino al 28 gennaio 2026, [Kaggle](https://www.kaggle.com/datasets/liewyousheng/historical-etf) e interrogazioni giornaliere [DoltHub](https://www.dolthub.com/repositories/post-no-preference/stocks). DoltHub e la copia dell'archivio USA appartengono alla stessa famiglia. Le interrogazioni mirate nel 2026 non estendono uniformemente tutte le serie. Su 3.474 simboli, 3.219 hanno almeno una copertura esterna.
- Le pubblicazioni [iShares](https://www.ishares.com/us/library/tax) e [State Street](https://www.ssga.com/us/en/institutional/resources/documents/etf-dividend-distributions) permettono 12.229 confronti sulle distribuzioni USA. Restano in quarantena 83 differenze superiori a 0,001 USD. Dei frazionamenti verificati sui prezzi, 344 sono plausibili e 128 senza conferma. La copertura degli eventi 2026 è incompleta. Le richieste senza riscontro, troncate o limitate dal piano di accesso non sono prove di assenza.

## 4. Decisione

**ALFY-02 resta sospeso.** I 17 test, i tagli temporali e il ricalcolo separato di 929 medie ADV verificano il codice sulle estrazioni disponibili. Mancano ancora versioni storiche con data di pubblicazione per ogni barra, copertura completa degli strumenti cessati, eventi e identità senza ambiguità. I filtri retrospettivi sui cataloghi possono introdurre selezione dei sopravvissuti. Per gli USA la mediana di 855 strumenti liquidi dopo i filtri precede la deduplicazione e il controllo completo dello storico. Non è comparabile direttamente con gli 85 di TR.

Per la ricerca successiva conservare le due versioni TR, verificare gli eventi prima dei target e ottenere i registri storici delle quotazioni cessate. Nessun addestramento, stima di performance o modifica della strategia Perseo in questo ciclo.
