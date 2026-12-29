# ALFY-01D | Verifica e replica

## Controllo dell'archivio privato

Estrarre Alfy_01D.zip in una cartella vuota. Eseguire i comandi dalla radice estratta. L'archivio è verificabile senza rete. Python 3.12.16 con pandas 2.2.3, NumPy 2.3.5, Polars 2.2.0, PyArrow 25.0.1 e pytest 9.2.0. Per le analisi sono stati usati anche exchange_calendars 4.13.4, Matplotlib 3.10.8, openpyxl 3.1.5 e PyMuPDF 1.26.6.

```bash
sha256sum --quiet -c SHA256.txt
export POLARS_MAX_THREADS=4 OPENBLAS_NUM_THREADS=1
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q test_d.py
python gate_d.py --require-02
```

Risultati attesi per questa versione, 36 test superati e uscita 2 all'ultimo comando con messaggio di sospensione. Un errore di lettura o impronta blocca comunque l'uso. Il controllo esige quattro esiti PASS espliciti in ciascuno dei tre panieri. In questa versione le carenze sono codificate per categoria. La sola scomparsa di un'eccezione produce REVIEW fino alla verifica del dato fornito. Non esiste un percorso automatico di promozione senza evidenze aggiuntive.

## Come consultare gli storici

- `private/XETRA_research_D.parquet`, chiave isin e date, riporta 3.204.562 righe. Selezionare tr per TR. I 20 campi di 01C sono integri. confirmed_factor identifica i due eventi datati. event_gap, split_window e ready_sensitivity descrivono il controllo su 253 sedute. Consultare anche XETRA_events.parquet, SPYI_audit.parquet e 540J_audit.parquet. I prezzi nominali ricostruiti servono esclusivamente al controllo delle unità.
- `private/USA_research_D.parquet`, chiave ticker e date, riporta 4.652.216 righe. I 22 campi iniziali sono integri. cash_research_D è un valore aggiuntivo. Le assenze restano nulle. Il registro USA_cash.parquet comprende anche eventi senza prezzo associabile. Le 83 rettifiche sono tutte agganciate alle rispettive righe ed esposte in cash_83.csv. split_reported e factor_as_reported conservano le segnalazioni. Per i casi documentati usare action_review, confirmed_factor, scale_unresolved e basis_original insieme a USA_splits.csv e split_prices.csv. Su 152 eventi documentati, 126 sono associabili per ticker e giorno. Nessuna moltiplicazione automatica dei prezzi. liquid_sensitivity_D è la maschera di liquidità in assenza di eventi segnalati nella finestra.
- Entrambi i file conservano le convenzioni [01C](../c01/REPLICA.md) per source_code e orig_*. L'esportatore confronta ogni colonna originale con il relativo ingresso, inclusi i valori assenti. approved_for_model rimane falso. Gli eventi ricostruiti, le quotazioni terminali, i campi di audit e le maschere retrospettive devono restare esclusi da feature, universo operativo, target e valutazioni dei modelli.
- `private/USA_899.csv` conserva la popolazione segnalata. USA_terminal.csv separa chiusura, liquidazione, rapporto di concambio ed eventuali date ipotetiche. Un prezzo associato al ticker in questa tabella non è prova di identità. Per i 99 riscontri stretti filtrare eligible_reconstruction. Le posizioni aperte e i dati contraddittori restano in USA_exit_priority.csv. I 36 casi da approfondire hanno priority vero. Per le nove serie assenti filtrare anche outside. USA_exit_history.parquet è una raccolta di candidati su data e simbolo con identificativo SEC. Il limite di fine mese è un confine della ricerca, mai un ordine di vendita.
- Per la priorità si calcola la media dei 21 prodotti close × volume su sedute consecutive con scambi. Occorre almeno un superamento della soglia con 253 sedute consecutive disponibili prima del mese della cessazione, senza mesi contraddittori e senza rendiconti relativi a periodi terminati oltre un anno dopo. Questo controllo può includere prodotti successivamente esclusi per leva, identità o altre ragioni.
- `private/EU_77.csv` conserva le date amministrative e operative distinte. EU_former.csv registra anche le assenze dall'ultima fotografia, insufficienti per inferire un'uscita. USA_log.csv, USA_pairs.csv, USA_ADV21_paired.csv e USA_aliases.parquet permettono di verificare le revisioni e il rischio di duplicati sotto simboli diversi.
- Le tabelle giornaliere in results comprendono 1.742 sedute Xetra e 1.718 USA nel periodo di analisi. Per riprodurre le finestre allineare prima le sedute locali. Nessun riempimento di prezzi. Il 2026 è parziale.

## Rigenerazione dalle fonti

Il repository Test ospita codice, fonti degli eventi e risultati aggregati. L'archivio privato contiene i pannelli elaborati, gli elenchi e i registri delle interrogazioni. I file grezzi scaricati e gli estratti privati delle prove precedenti restano separati. Per la rigenerazione integrale servono anche il progetto Alfy con src, b01 e c01, i 16 ingressi elencati in results/inputs.csv, i documenti emittente di 01C e le risposte delle fonti. I nove file comuni con la consegna 01C sono stati riconciliati con le sue impronte. Le interrogazioni successive possono restituire versioni diverse.

Lavorare nella sottocartella d01 di una copia, con PYTHONPATH impostato a ..:../b01 e i controlli precedenti disponibili. Mantenere separati private/web per le risposte, private/ariva per le pagine compresse e results per i registri. La selezione delle 128 eccezioni è in private/inspect.csv. Le tabelle notices.csv, scale.csv, exits.csv e priority.csv riportano le letture documentali con link. Alcuni siti hanno consentito la consultazione web ma respinto il download diretto. Per tali siti occorre rileggere il documento collegato. Non è attribuita un'impronta a un download fallito.

I moduli online_d, queries, issuers, extend, extend_more, retry_d, closing_online, closing_retry, final_prices e priority_online raccolgono le fonti. Per ripetere una singola richiesta, usare l'URL e la chiave del registro corrispondente. Non sostituire una risposta con impronta diversa nel run originale. Le pagine SQL incomplete restano nei log e sono escluse. Verificare private/web_manifest.csv e private/exit_log.csv. Con gli ingressi della versione esaminata, eseguire in ordine i seguenti comandi in una copia di lavoro.

```bash
export PYTHONPATH=..:../b01
python evidence.py /mnt/data/Alfy_01C.zip
python exits_d.py
python exposure_d.py
python cash_d.py
python panels.py
python split_d.py
python temporal.py
python export_d.py
python chart_d.py
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q test_d.py > results/tests.txt && python gate_d.py
python gate_d.py --require-02
```

Le impronte di gate01D.json includono il verbale dei test, che contiene il tempo di esecuzione. Verificare SHA256.txt prima di rigenerare. L'esito sullo stesso insieme di dati deve rimanere BLOCKED.
