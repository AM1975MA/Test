# ALFY-01C | Uso dei dati e replica

Il pacchetto privato contiene i dati per lo studio e gli elenchi delle eccezioni. Il repository Test conserva codice e risultati aggregati. La data corrisponde alla seduta locale. Evitare di calcolare le finestre sulle sole righe disponibili di un ETF. Prima allineare le serie alle sedute della borsa, senza propagare prezzi o volumi.

## Quali file aprire

- `private/XETRA.parquet` contiene 3.204.562 righe EU in EUR su chiave data e ISIN. Applicare `tr = true` per TR. I campi open, high, low, close e volume contengono la versione di ricerca. Se source_code è diverso da zero, orig_open, orig_high, orig_low, orig_close e orig_volume conservano i valori precedenti, anche se assenti. Se il codice è zero valgono direttamente i campi principali. adj_original resta quello del fornitore, senza aggiustamenti sintetici. split, dist, ret_research e adv21 possono mancare. Il rendimento viene escluso sulle coppie di sedute prive di scambi o eventi utilizzabili, in caso di split o movimento assoluto ≥ 25%. Sui prezzi corretti manca la convalida sistematica con una seconda serie rettificata. ready precede la rimozione dei cloni.
- `private/TR_ready_windows.parquet` contiene le sole righe TR che soddisfano ready, uniche per date e isin. Per il confronto più restrittivo filtrare dual_only, unire su entrambe le chiavi e ricalcolare i cloni. Per le correlazioni conservare la storia precedente completa di ret_research. complete ammette tutte le correzioni accettate, no_6_7 esclude 6 e 7, dual_only accetta solo 2 e 5 oltre agli originali, no_repair esige 253 prezzi originali. Sono criteri descrittivi di affidabilità.
- `private/USA_research.parquet` contiene 4.652.216 righe in USD su data e ticker, inclusi casi esclusi. Le colonne orig_* seguono la stessa convenzione. Usare screen_research per il controllo aggiuntivo su nome, strumenti a leva o inversi, identità SEC, prezzi e conflitti. liquid_research impone anche ADV21. L'identificazione combina riscontri datati e filtri retrospettivi su simboli ed emittenti. Non usare queste maschere per attestare l'universo disponibile al tempo.
- `private/US_events.parquet` riporta il confronto fra emittente e archivio. Un valore cash_observed mancante rimane ignoto. cash_conflict indica conflitto. Non applicare automaticamente split_reported a serie che potrebbero già incorporare il frazionamento. split_plausible_raw_pair controlla la plausibilità sulla serie secondaria.
- `private/alerts.parquet` ripercorre i 948 casi TR. `private/XETA_exits.parquet` conserva separatamente gli scambi osservati su strumenti cessati. I due file *_unresolved.parquet distinguono previous ed extended. In questi file i prezzi sono soltanto proposte scartate, anche quando bar_valid è vero. Il dettaglio dei 31 casi USA precedenti è anche in CSV.
- Le chiavi sono in XETRA_keys.csv e USA_series.csv. WEB_sources.csv contiene origini e impronte degli scaricamenti verificati. ariva_log.csv registra le pagine esaminate. I file *_years.csv riportano le mediane giornaliere di ciascun anno. Usare i file JSON per i totali.

## Provenienza delle correzioni

| Codice | Xetra | USA |
|---:|---|---|
| 0 | Originario | Originario |
| 1 | FT con confronti storici | Archivio OHLCV USA |
| 2 | FT e aggregato intraday Xetra | Serie secondaria Kaggle |
| 3 | Solo aggregato intraday | Archivio e seconda serie concordi |
| 4 | Inutilizzato | Riscontro puntuale isolato, escluso dalla maschera |
| 5 | FT e ARIVA Xetra | DoltHub con confronto sulla seduta precedente |
| 6 | FT con conferma del controvalore su ARIVA | Inutilizzato |
| 7 | FT con identificazione nel registro mensile e storia recente | Inutilizzato |

Il controllo doppio Xetra richiede chiusure distanti meno di 15 punti base e quantità identiche. Il codice 6 confronta soltanto prezzo per quantità in aggiunta alle verifiche storiche. FT con codice 1 o 6 richiede almeno cinque accordi storici e almeno il 75% di confronti compatibili nelle 42 sedute precedenti. Il codice 7 usa il registro di due mesi prima, almeno cinque osservazioni FT nelle 21 sedute precedenti e un controllo della scala di prezzo. L'ultima quotazione precedente è usata solo come controllo delle anomalie. La soglia ADV21 resta un milione, includendo i volumi zero osservati e richiedendo scambi positivi in t.

## Controllo ripetibile dal pacchetto

Da una copia estratta verificare prima le impronte dalla cartella radice. Il comando robust.py usa i pannelli consegnati, il calendario e il codice dei cloni. Riscrive il solo dettaglio delle finestre e la tabella di sensibilità. Confronta la ricostruzione completa con i conteggi giornalieri salvati.

```bash
sha256sum -c SHA256.txt
cd alfy/c01
export PYTHONPATH=..:../b01
export POLARS_MAX_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests_c.py
python robust.py
python plot.py
```

Ambiente usato con Python 3.12, NumPy 2.3.5, pandas 2.2.3, Polars 2.2.0, PyArrow 25.0.1, SciPy 1.17.0, exchange-calendars 4.13.4, Matplotlib 3.10.8, PyYAML e pytest 9.2.0. Il progetto include il lock delle dipendenze di base. Per i fogli e i PDF servono anche openpyxl 3.1.5, xlrd 2.0.1 e pdftotext.

## Ricostruzione a partire dalle fonti

Servono gli archivi privati originali, la [replica di ALFY-01B](../b01/REPLICA.md) con ALFY-00 valido e una copia con le stesse impronte delle fonti online. Il pacchetto di ricerca non contiene tutti gli scaricamenti grezzi. Nuove estrazioni da URL variabili vanno trattate come una revisione distinta. Le richieste ai servizi che hanno restituito errori non sono necessarie per usare i risultati.

1. Preparare private/web, private/ariva e results. Consultare i registri CSV e gli script di acquisizione online.py, more.py, exchange.py, deltas.py, ariva.py, events_net.py, usnet.py, dolt.py, gap_us.py e retry.py. I file giornalieri delle interrogazioni USA includono anche la data di controllo. Verificare le impronte prima di sostituire una cache.
2. Ricostruire gli estratti con ingest.py ft bins us, registry.py, delta_check.py e us_sources.py oltre al riscontro ARIVA. A parità di input eseguire repair_eu.py e repair_us.py. Entrambi confrontano i prefissi con ricalcoli su intervalli troncati. Le anagrafiche europee sono ricontrollate su altri quattro tagli temporali.
3. Eseguire audit.py, finalize.py, tests_c.py con pytest, robust.py e plot.py. Confrontare results/audit.json, results/scope.json, results/TR_stress.csv e i conteggi giornalieri. Le 272 impronte verificate e le 225 pagine mensili accettate attestano le copie usate, senza stabilirne la disponibilità storica. ALFY-02 rimane sospeso.
