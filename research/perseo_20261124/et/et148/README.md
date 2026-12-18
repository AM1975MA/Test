# ET148 A–E · Episodi di prezzo e memoria cumulativa

18 dicembre 2026 · [Protocollo registrato](https://github.com/AM1975MA/Test/blob/29b78b4aaad7f2bbb10e71c0c116f4b495817d45/docs/perseo/esperimenti/2026-12-18_ET148ABCDE_v1.md) · [Blocco prima delle metriche](https://github.com/AM1975MA/Test/blob/be057b0b19470f87abbfc03e4de7cbc6e13c72f4/research/perseo_20261124/et/et148/lock.csv)

**Decisione.** Conservare il registro e il classificatore come riferimento sperimentale. Gli allarmi concentrano episodi riconoscibili, soprattutto quando il movimento è già in formazione. Resta da dimostrare la previsione del rendimento successivo. Nessuna modifica di R, degli altri layer, dei pesi, degli ordini o del conto. Nessuna automazione attivata.

## A · Dati e significato dei tag

Tutti i rappresentanti idonei P01 (ok e rep), dalla data del piano fino al successivo, ultimo elenco fino al 31 ottobre 2026. Si aggiorna il prezzo ogni seduta e si conserva l'ultimo elenco disponibile. Non si anticipa il rinnovo né si ricostruisce un'idoneità giornaliera diversa. USD per USA, EUR per EU e Trade Republic (TR). Chiusure Q e rettifiche locali ET146 fino al 12 novembre 2026 per maturare gli esiti. Dati di prezzo storici, disponibilità originaria e total return da verificare. Una linea per famiglia e piano. Tra panieri possono ricorrere esposizioni simili.

| Mercato | Ticker distinti idonei | ETF-giorno idonei | Validi 2022–26 | Validi da gennaio 2024 |
|---|---:|---:|---:|---:|
| USA | 72 | 85.981 | 85.981 | 50.481 |
| EU | 125 | 125.838 | 116.313 | 71.200 |
| TR | 1.343 | 1.017.814 | 882.204 | 581.470 |

Totale 1.084.498 validi, 145.135 esclusi per copertura, prezzo o volume, nessun riempimento. Richieste 16 chiusure consecutive positive, volume positivo oggi e almeno 45 rendimenti su 63 per la scala. Su 570.043 righe nessun tag attivo, su 89.213 più tag. Gli ottanti non entrano nelle definizioni.

z è lo spostamento logaritmico in cinque sedute diviso per la volatilità giornaliera, con minimo 0,5%, moltiplicata al denominatore per √5. La volatilità è misurata prima delle cinque sedute. b descrive le dieci sedute che precedono il movimento con la stessa scala giornaliera e √10. Efficienza = spostamento assoluto diviso per il percorso assoluto. Escursione = massimo meno minimo delle sei log chiusure, normalizzato come z.

| Tag | Definizione alla chiusura | Inizi verificati USA / EU / TR dal 2022 |
|---|---|---|
| R1 rimbalzo | b ≤ −1 e z ≥ 0,75 | 1.401 / 1.870 / 13.490 |
| R2 inversione candidata | b ≤ −1, z ≥ 1 e intera discesa recuperata | 287 / 341 / 2.701 |
| R3 crescita regolare | 0,6 ≤ z < 2, efficienza ≥ 0,6, almeno quattro rialzi | 3.696 / 4.870 / 36.606 |
| R4 crescita esplosiva | z ≥ 2 e rendimento semplice ≥ 4% | 746 / 811 / 5.724 |
| R5 accelerazione | b ≥ 0,5, z ≥ 1 e velocità media almeno 1,5 volte la precedente | 1.427 / 1.835 / 13.445 |
| S1 stagnazione | valore assoluto di z ≤ 0,25 ed escursione ≤ 0,55 | 3.547 / 5.186 / 40.759 |
| S2 consolidamento | valore assoluto di b ≥ 1, di z ≤ 0,35 ed escursione ≤ 0,85 | 2.525 / 3.257 / 23.712 |
| S3 laterale volatile | valore assoluto di z ≤ 0,35 ed escursione ≥ 1 | 2.444 / 3.099 / 21.989 |
| D1 correzione candidata | speculare a R1 | 1.340 / 1.425 / 11.929 |
| D2 inversione ribassista candidata | speculare a R2 | 268 / 308 / 2.409 |
| D3 discesa regolare | speculare a R3 | 2.752 / 3.594 / 26.400 |
| D4 crollo | z ≤ −2 e rendimento semplice ≤ −4% | 795 / 1.042 / 6.831 |
| D5 accelerazione negativa | speculare a R5 | 1.198 / 1.584 / 10.679 |

Il tag identifica una prima configurazione osservabile. Non retrodata l'inizio economico e non certifica che l'inversione duri. Le soglie sono scelte di ricerca. Riducendo o aumentando entrambe le soglie R4 del 20%, i giorni attivi nel 2024–26 passano da 9.857 a 23.125 o 4.200. Per D4 da 12.292 a 21.277 o 7.834. Controllo di sensibilità sui giorni, senza riaddestramento.

## B · Registro

Chiave univoca mercato, ticker, tag e prima data. Una pausa di una seduta mantiene lo stesso episodio, due assenze osservate lo chiudono. Una lacuna o un cambio di idoneità censura il percorso. Il segnale deve essere preceduto da due sedute osservate senza quel tag. Su 275.399 registrazioni, 7.077 hanno origine non verificabile e sono segregate. Dei 268.322 inizi verificati, 262.018 risultano chiusi e 6.304 censurati in seguito. Dal 2024 gli inizi verificati sono 167.165. Un movimento con più etichette produce più episodi-tag, non osservazioni indipendenti.

## C e D · Apprendimento

Alla chiusura di ogni giorno il sistema stima, per ciascun tag assente oggi e ieri, la probabilità di almeno un nuovo inizio entro 1, 3, 5, 10, 21, 42 o 63 sedute. La variante 610 cerca solo nelle sedute 6–10. In questo controllo i cinque rendimenti di movimento sono tutti futuri, ma il contesto precedente può essere in parte noto. Il modello segue il ticker fino a scadenza anche se l'idoneità cambia. Per l'esito servono dati validi per l'intero percorso. Nessun esempio viene usato prima del giorno seguente alla scadenza, anche se il tag si è già manifestato.

Classificatore incrementale di frequenze condizionate per tag, mercato e orizzonte. Stima globale con mezzo caso positivo su uno equivalente. Frequenze per z regolarizzate con 100 casi equivalenti alla frequenza globale. Cinque estensioni singole di z (b, impulso giornaliero, efficienza, escursione, volatilità) con 100 casi equivalenti a z. Il modello congiunto usa tutte le variabili e 100 casi equivalenti alla media delle estensioni. Soglie nel protocollo. Le date sovrapposte sono esempi distinti di previsione. Nessun decadimento o scarto delle prime osservazioni.

Il moto precedente b riduce maggiormente l'errore dei rimbalzi tra le estensioni singole a cinque giorni in tutti i mercati. Per la stagnazione prevale l'escursione. Il modello completo riduce il Brier rispetto sia alla frequenza sia al solo z con bande favorevoli in 12 tag su 13 USA, 11 EU e 10 TR. Eccezioni USA R2, EU R4 e D4, TR D2, D4 e D5. La significatività riguarda il Brier mensile, non il rendimento. Bootstrap prespecificato su 34 mesi, 26 differenze per mercato, 12.000 repliche per blocchi di 3, 6 e 12 mesi, nessuna replica omessa. Le altre metriche sono descrittive.

**Controllo della memoria.** In tutte le 24 serie le frequenze finali delle 1.350 combinazioni di contesto coincidono con la ricostruzione integrale. Ripartendo da fine 2025 si ottiene esattamente lo stesso stato finale, compresi tutti i controlli marginali. Verificati 4.800 obiettivi giornalieri e i 13 casi sintetici. Il modello incrementale ha un Brier inferiore a quello congelato a fine 2023 in 106 dei 117 confronti tag-anno-mercato a 5 sedute. È un confronto descrittivo aggiuntivo. Conservare tutti i conteggi non garantisce prestazioni immutate nel tempo.

## E · Allarmi e anticipo

Allarme per il primo decile dei candidati di ciascun giorno per mercato e tag, arrotondato in alto, parità secondo l'ordine dell'archivio. A 5 giorni su 8.477.308 previsioni tag-giorno dal 2024 sono valutabili 8.229.901, le altre 247.407 hanno lacune. Alle scadenze maggiori restano anche esiti in attesa, indicati in availability.csv. Precisione = quota degli allarmi valutabili seguiti da un inizio. Copertura eventi = quota di inizi distinti con almeno un allarme tra quelli con almeno un'occasione valida. Anticipo mediano del primo allarme utile rispetto alla prima rilevazione tra gli episodi anticipati.

| Tag | Precisione USA / EU / TR | Copertura eventi USA / EU / TR | Anticipo in sedute USA / EU / TR |
|---|---|---|---|
| R1 | 21,8 / 20,0 / 21,7% | 70,6 / 64,3 / 65,8% | 4 / 4 / 4 |
| R4 | 12,7 / 8,0 / 10,5% | 80,1 / 63,7 / 73,0% | 3 / 3 / 3 |
| S1 | 44,4 / 49,4 / 55,8% | 52,3 / 50,9 / 48,4% | 2 / 2 / 2 |
| D3 | 25,0 / 22,8 / 25,0% | 53,0 / 50,8 / 54,7% | 2 / 2 / 3 |
| D4 | 9,5 / 8,0 / 8,3% | 68,9 / 57,4 / 62,1% | 3 / 3 / 3 |

Esempio USA R4, 355 episodi anticipati su 443, ma 667 allarmi positivi e 4.602 falsi. Più allarmi possono precedere lo stesso episodio. La frequenza di base è 4,32%. Nelle sedute 6–10 la precisione scende al 6,39% su una base del 4,36%. R1 passa da 21,8 a 18,7% contro una base del 7,0% circa.

**Controllo successivo sugli esiti di prezzo.** Negli USA dopo un allarme R1 il prezzo è superiore dopo cinque sedute nel 53,7% dei casi, contro il 57,3% di tutti i candidati R1. Limitando entrambi ai casi già scesi di almeno il 3% in dieci sedute, il confronto diventa 55,0% contro 54,7%. Per R4 il rendimento da oggi a cinque sedute supera o raggiunge il 4% nell'8,8% degli allarmi contro 6,4% di base. Per D4 le perdite di almeno il 4% sono il 6,2% contro 4,7%, ma anche i rialzi di almeno il 4% salgono al 10,4% contro 6,2%. Il tag può dunque individuare alta variabilità e movimenti in corso. Verificare su nuove date la direzione da oggi a scadenza a parità di contesto, separando avvio e prosecuzione.

## Replica e lettura

Dalla directory research/perseo_20261124/et del ramo usare bash et148/replica.sh con PERSEO_Q impostata al percorso assoluto dell'archivio Q privato originale, input forecast ET119 e manifesto ET137. Python 3.12, NumPy 2.3.5 e pandas 2.2.3. Autocontrolli dello stesso autore. Le misure replicano le impronte delle previsioni complete prima della valutazione. Nessuna nuova fonte esterna.

Nel pacchetto privato ogni mercato ha episodes.csv.gz, daily.npz (giorni, ticker, famiglia, validità, tag e classi degli ingressi), ledger.npz (indici da zero, tag candidati e obiettivi), alerts.npz, trace.npz e states.npz. Le maschere usano dal bit 0 al 12 l'ordine R1–R5, S1–S3, D1–D5. Nei campi y del registro 16384 indica percorso incompleto, 32768 orizzonte non maturato. Per gli altri valori leggere solo i bit attivi in risk. La maturazione è day_index più orizzonte, 10 per 610. Gli stati salvati sono quelli prima della previsione del giorno, il successivo aggiornamento deve recuperare gli esiti maturati da quel giorno incluso. Per ricostruire le probabilità dal pacchetto estratto, dalla cartella che contiene et148 eseguire python et148/query.py USA 2026-10-02 5. Sostituire mercato, seduta e orizzonte a piacere. L'esempio incluso è storico.

[Copertura](coverage.csv) · [Registro aggregato](events.csv) · [Sintesi](focus.csv) · [Tutti gli orizzonti](results.csv) · [Inizi distinti](distinct.csv) · [Bande](bands.csv) · [Memoria](audit.csv) · [Rendimenti successivi](forward.csv). In results i Brier sono medie dei mesi, precisione e richiamo sono rapporti sui singoli esempi. In forward alert_only falso identifica tutti i candidati, inclusi gli allarmi.