# Verifica di ALFY-01I

30 dicembre 2026 · [Piano](PIANO.md) · [Esito e fonti](README.md)

## Controllo privato senza rete

Estrarre Alfy_01I.zip in una cartella vuota. Eseguire i comandi alla radice dell'estrazione con Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, PyArrow 25.0.1 e pytest 9.2.0. Non usare Python con le asserzioni disabilitate.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c SHA256.txt
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q verify_i.py
python gate_i.py --verify
python gate_i.py --require-02
```

L'ultimo comando termina con codice 2 perché la linea ufficiale è sospesa. Lo stesso vale per --require-03. I test verificano il calcolo e la coerenza interna. Le informazioni non documentate sulle versioni storiche dei dati rimangono tali.

Lo ZIP contiene le quattro matrici dei punteggi per titolo, classifiche, prezzi di entrata e uscita, flussi inclusi, copertura, stime di costo e suddivisioni per data. Comprende anche le tabelle e il rapporto HTML utilizzabile offline. I pannelli giornalieri completi delle precedenti fasi sono conservati nei rispettivi archivi. Su GitHub si pubblicano il codice, il piano, i riepiloghi e le impronte delle verifiche. La consegna privata include anche i dati individuali e le esportazioni JSON.

## Ricostruzione delle statistiche senza nuovi fit

Eseguire su una seconda estrazione. L'originale deve restare immutato per le impronte. Le righe di ciascun file private/*_scores.parquet sono già fuori campione. Una sezione esclusa dalla valutazione conserva i propri punteggi. Per ricostruire la tabella completa dalle matrici e i valori del cruscotto senza prezzi esterni usare i comandi seguenti. Le sintesi di confronto, spread esteso, segnali e temi sono incluse nel pacchetto.

```bash
python explain_i.py
python explain_i.py --screen
python pairs_i.py
python usa_i.py
python weekly_i.py
python export_i.py
python dashboard_i.py
```

Per ripetere anche il controllo grafico occorrono Playwright e Chromium. Impostare CHROMIUM al percorso del binario e avviare check_dashboard.py. Il test esamina 16 combinazioni per ciascuna larghezza di 390 e 1.220 pixel.

## Ricostruzione integrale

Seguire la [procedura G2](../g01/REPLICA.md) nella stessa radice alfy, compresi gli archivi B, C, D, E e F. Ripristinare gli intermedi della soglia 1000000. Servono in particolare alfy/g01/private/1000000, il codice e gli ambienti di G2 e F2, i dati di D ed E, il ramo h01 e i pacchetti originali G2 e H1 estratti separatamente con i rispettivi manifesti intatti. Il confronto con le impronte degli intermedi permette di controllare l'ambiente. In assenza di tali intermedi la riproduzione integrale non è certificabile con il solo ZIP di 01I.

Impostare G2 e H1 sui due percorsi assoluti di estrazione, ARCHIVE_DIR sulla cartella degli archivi privati originali, PYTHONPATH per scikit-learn e LightGBM se necessario. Avviare dalla cartella alfy/i01. Per gli ingressi pubblici mantenere le versioni già verificate. Se la fonte serve una versione differente, non sovrascrivere l'archivio congelato.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 POLARS_MAX_THREADS=4
mkdir -p results private cache/rebuild
python sec_get.py
python sec_read.py
python noise_i.py
python minute_get.py
python replay_i.py XETRA
python replay_i.py USA
python labels_i.py
python panel_i.py
python compare_i.py
python signal_i.py
python explain_i.py
python screen_i.py
python integrity_i.py
python rescored_i.py
python explain_i.py --screen
python pairs_i.py
python usa_i.py
python weekly_i.py
python coverage_i.py
python export_i.py
python dashboard_i.py
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q verify_i.py
```

minute_get.py legge la lista USA dell'estrazione G2. La consegna include la porzione al minuto già filtrata e verificata per cui si può omettere il relativo recupero. L'archivio orario esaminato con intraday_get.py è fuori dall'analisi. Il punto di riferimento per i dati al minuto è [CryptoSpartan](https://huggingface.co/datasets/CryptoSpartan/stocks_bars_1m/tree/0c6f25f287918b1421c2572d2c9e2b75bd8959a9). Confrontare le impronte dei 30 intervalli scaricati con results/minute_ranges.csv della consegna. L'incrocio per intervalli di ticker e l'archivio parziale non dimostrano l'assenza di altri prezzi altrove.

## Criteri e verifiche

- Prima dei confronti sono state verificate le consegne G2 e H1, comprese 24 e 16 prove rispettivamente, e gli archivi SEC N-CEN, 31 su 31 con impronta corrispondente. I 62 test aggiuntivi su cammini puramente casuali, 100 simulazioni per orizzonte, non respingono il nullo neppure singolarmente al 5%. Gli ordini sintetici sono indipendenti dai prezzi. Il test misura selezione, ordinamento e tempistica in apertura. I controlli dei modelli originali sono quelli di G2. I dati al minuto sono un controllo distinto e non costituiscono un test completo del motore di esecuzione.
- Calcolo indipendente dei 21 prodotti chiusura per volume nell'unità dell'epoca. Tutte le ammissioni superano il milione USD o EUR. Deduplicazione tramite componenti con correlazione a 63 giorni superiore a 0,98 e massimo ADV21. Il controllo separato dei gruppi tematici utilizza il legame medio con soglia 0,80. Non sono la stessa operazione. Nessuna modifica delle classifiche in base a esiti o costi osservabili.
- Tre componenti PCA su 252 rendimenti fino a t. Il rendimento futuro serve alla proiezione del target, mai alla base. Segnale di ricerca composto dalla media dei ranghi di Ridge con alpha 1000 e LightGBM Huber con 40 alberi, profondità 3, 7 foglie, minimo 100 esempi, frazione di colonne 0,7, passo 0,04, L2 di 10 e seme 42. Nessun tuning. Le macroclassi certificate non erano presenti in G2. I temi a data storica sono solo una prova di attribuzione successiva.
- Segnali alla chiusura, entrata all'apertura successiva, uscita dopo H sedute con somme distribuite registrate, escluso il giorno di entrata. Per i casi di chiusura anticipata si conserva il prezzo riconciliato oppure un valore mancante. Non si presume osservabile l'ultima quotazione. La verifica su chiusure e barre esclude gli anticipi. Campionamento ogni H e addestramento espansivo. La maturità più recente nel fit precede il test di almeno H sedute intere. Verificati 144 blocchi storici, ristimati i 48 USA e altri 48 dopo quarantena.
- Le matrici di ammissione, feature e target dei tre universi e i quattro file con le stime USA coincidono byte per byte con le 13 copie intermedie di riferimento. Le metriche H1 sono riprodotte su 12 casi. I punteggi di EU e TR sono congelati. I test empirici non escludono errori condivisi dai dati originali.
- Denominazioni dal [registro SEC](https://www.sec.gov/data-research/sec-markets-data/form-n-cen-data-sets) dal giorno dopo il deposito, fino a 550 giorni. Per Xetra il termine mensile è ritardato di 32 giorni, età massima 100. Il controllo sui nomi elimina falsi positivi come Goldman Sachs nei metalli e i nomi di indici che escludono energia. Il ritardo non garantisce la disponibilità effettiva. IS_MULTI_INVERSE_INDEX e nomi non bastano a riconoscere tutte le esposizioni multiple. Le verifiche sui mandati sono retrospettive. L'uso di una lista anagrafica ricostruita a posteriori può generare distorsione da sopravvivenza.
- Orario di New York con ora legale. Per ciascuna gamba, primo prezzo del minuto 15:30 nella banda giornaliera con tolleranza 1 pb e volume positivo. Richiesti orario, sessione valida e confronto del primo prezzo delle 09:30 e ultimo delle 15:59 con i due estremi temporali giornalieri entro 50 pb. Non si tratta di certificazione di prezzi eseguibili. Confronti mediati prima per data. Per Xetra, iXLM di H1 in fasce di mezz'ora alle 09:00 e 15:30. Tre mesi del 2021 mancanti. Nessuna simulazione dei prezzi a partire da iXLM.
- La stima Abdi–Ranaldo è pari a 10.000 volte la radice della parte non negativa della media di 21 prodotti. Indicando con c il log della chiusura e con m la semisomma dei log di massimo e minimo, ciascun prodotto vale 4 × (c precedente − m precedente) × (c precedente − m attuale). Il vincolo di coppie valide e consecutive esclude le distribuzioni. La prova aggiuntiva conserva le 21 osservazioni valide più recenti entro 42 sedute ed è documentata in coverage_i.py. È un estimatore alternativo su finestre di diversa durata. Non sostituisce le quotazioni del libro ordini.
- Le 180 differenze lorde fra alternative e modello iniziale, i 12 margini e le 12 differenze nette rispetto al momentum sono tre famiglie di test distinte. T bilaterale con tre ritardi Newey–West sulle date disponibili in ordine, correzione di Holm per famiglia. Gli esiti per tema, le rimozioni a posteriori di date, la quarantena, il confronto 2026 e la finestra estesa sono descrittivi. Nessun campione indipendente.

## Dizionario

| File in results | Cosa contiene |
|---|---|
| Alfy_01I.csv e .json | 272 righe, 204 per le 12 combinazioni previste e 68 per le quattro USA ricalcolate. Ogni combinazione ha 17 righe. Le colonne extended_ riguardano il controllo successivo sulla Top 10. |
| reference, alternatives, comparison | Sintesi originali, famiglie statistiche ed esiti per variante. I file screen_ sono separati per la quarantena USA. |
| signal, deciles, themes, periods | IC intero e parziale, curve dei decili, contributi e annualità. Le quote dei temi usano un peso uguale per ogni data e poi per ogni titolo coperto in quella data. |
| missing_cost, flex, flex_themes | Causa dei vuoti nelle stime, recupero di copertura, confronto esteso e attribuzione 2026. |
| usa_bridge, us_breakdown, us_windows, us_dates_2026, us_2026 | Effetti separati di calendario, disponibilità, commissioni comuni, spread e contributi tematici rispetto al momentum. |
| timing, minute_coverage, units_exit, gaps | Rendimento assoluto in orari diversi, copertura intraday, unità di prezzo e salti da ispezionare. |
| sensitivity, details, fees | Sottoinsiemi ex post, rotazione indicativa, controllo sul decile di volatilità e costo a 0, 5 o 10 pb per lato, con moltiplicatori da 1 a 3. |
| folds, integrity, audit, review, gate01I | Separazione temporale, cloni, qualità, quarantena e motivo del blocco. |

Il campo panel distingue frozen, copia storica G2, e screen, nuova stima USA. Le date con almeno dieci rendimenti osservabili e copertura di almeno 80% entrano nel calcolo dell'IC. Il campo ic_hit indica la frazione di IC positivi e icir il rapporto medio su deviazione standard campionaria senza annualizzazione. Le diverse K condividono il medesimo IC. Per le esclusioni è misurato fra i titoli residui. La variante close usa prezzi di chiusura e conserva come confronto esterno il momentum in apertura.

edge è il vantaggio lordo con K esiti osservati. covered_edge usa i titoli con costi presenti su date complete con almeno 80% di costi stimabili. net_edge sottrae a covered_edge lo spread medio e 20 pb per un ordine da 1.000 e una spesa per lato di un'unità locale. net_10k ripartisce 10.000 fra K nomi. uniform15 e uniform30 valgono 15 o 30 pb per lato oltre alla commissione. delta e delta_net sono differenze sulle sole date comuni con la Top 10. I differenziali con momentum usano per entrambi i costi della stessa categoria. Il confronto per K diverse da dieci conserva momentum a dieci. p_holm si riferisce ai soli 180 contrasti del piano. La voce leverage nelle tabelle di audit registra solo il filtro lessicale e SEC originario, distinto dalla revisione economica in review.csv.
