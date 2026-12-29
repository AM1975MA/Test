# Verifica di ALFY-01E

## Verifica autonoma dell'archivio privato

Alfy_01E.zip è un aggiornamento incrementale di 01D. Contiene le osservazioni dei controlli, i registri delle richieste, i riferimenti, il codice, le impronte e i riepiloghi. I pannelli originali sono rimasti intatti. Il repository Test contiene codice, documenti di ricerca, riferimenti e conteggi aggregati. Tabelle di lavoro e prezzi di dettaglio sono nell'archivio privato.

Usare Python 3.12. Versioni usate nella verifica autonoma, pandas 2.2.3, numpy 2.3.5, pyarrow 25.0.1 e pytest 9.2.0. Per la figura serve matplotlib 3.10.8. Eseguire nella cartella estratta, prima di rigenerare qualsiasi file.

```bash
sha256sum --quiet -c SHA256.txt
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q test_e.py
python gate_e.py --verify
python gate_e.py --require-02
```

La consegna ha 23 test superati e uscita 2 all'ultimo comando, con messaggio ALFY-02 STOP. Un errore di impronta è distinto dallo stop per qualità insufficiente. La verifica confronta i file della consegna e il verbale originale. Ripetere i test a schermo non lo altera. La funzione passed richiede dodici esiti PASS. I problemi di 01D restano aperti fino a un riscontro esplicito, anche se una segnalazione scompare. Le tabelle di audit non sono input autorizzati per i modelli.

Per replicare senza rete la scomposizione delle 21 sedute, eseguire `python replay.py` in una copia, poi `python chart_e.py` per ricostruire la figura. L'attribuzione incrocia, per ogni seduta e ticker, il prezzo di una versione e il volume dell'altra. Il test di perturbazione aggiunge una seduta futura e verifica che la selezione resti invariata. Questo controllo locale non certifica l'intera storia del fornitore.

## File principali in private

| Tabella | Come leggerla |
|---|---|
| inputs.csv | 15 ingressi confrontati con le impronte già depositate. 11 file presenti direttamente nei manifesti, gli altri 4 nel registro degli estratti di 01D verificato sulla copia archiviata. |
| USA_36.csv, USA_899_E.csv | Chiave SERIES_ID. Le righe di strict_01D aggiungono una coppia reconciled_day_E e reconciled_E. Il prezzo è una chiusura storica candidata sulla data documentata. Non assumere eseguibilità intraday, corrispettivo di liquidazione o abilitazione del prodotto. |
| XETRA_77.csv, EU_followup.csv | Chiave ISIN. last_scheduled esclude i tre conflitti di data. first_conflict segnala tre altri ISIN con prima quotazione discordante. indicative_only non è prezzo eseguibile. |
| book_monthly.parquet, xetra_monthly_bounds.parquet, sample_2022.parquet | I limiti mensili su volumi in euro usano informazioni future. Vietato usarli nella selezione. L'estratto giornaliero copre una parte del 2022. |
| selected.csv, quarterly.parquet, full_windows.parquet | Selezione, verifica di una seduta e finestre complete. session è il giorno di valutazione e date quello del dato. Le due serie di prezzi si distinguono per then e now. |
| June_21.parquet, June_listings.csv, attribution.csv | 546 coppie, classificazioni storiche e quattro combinazioni di prezzo e volume. then è la revisione salvata dopo la chiusura. now è la copia estratta durante la ricerca. |
| provider_switches.parquet | Sole 255 difformità del confronto fra fonti. Copertura per anno in results/provider.csv. Non sommare ai cambi di versione. |
| actions_E.csv, scale_checks.parquet, nominal_observations.parquet | Stato di ciascun frazionamento, osservazioni complete e sole righe abbinate. usable_scale è diagnostico. Le analisi confrontano sedute prima e dopo l'evento. |
| alias_exclusions.parquet | Controllo degli intervalli dei cambi di ticker. Non concatenare i simboli retroattivamente. |

Le tolleranze sono scelte tecniche di diagnosi. Per le uscite USA si escludono barre OHLC incoerenti, quantità nulle, riusi noti e divergenze di prezzo di almeno 15 punti base tra i due archivi di confronto. Per i frazionamenti si richiedono almeno due osservazioni valide per lato, errore relativo delle mediane entro 0,2% per la scala dei prezzi e 1% per quella dei volumi, massimo scarto sul controvalore del 2% e coppia valida tra ultima seduta precedente e prima seduta della nuova unità. Nessuna ottimizzazione sui rendimenti. Le verifiche operano sulle disponibilità dei campi, con i limiti di copertura riportati nel rapporto.

## Rigenerazione completa

Servono anche il progetto Alfy con il controllo ALFY-00 valido, le sottocartelle b01, c01 e d01, gli estratti elencati in private/inputs.csv, gli archivi precedenti e le fonti originali. Dipendenze aggiuntive usate, polars 2.2.0, exchange_calendars 4.13.4, lxml 6.1.1 e PyYAML 6.0.3. ARCHIVE_DIR indica la cartella degli archivi Alfy_01B.zip, Alfy_01C.zip e Alfy_01D.zip. Il valore predefinito è /mnt/data.

I registri CSV di acquisizione in results contengono URL, chiavi e stato delle richieste. I documenti letti online sono collegati in usa_notices.csv, euro_notices.csv, extra_refs.csv e x_names.csv. In euro_quotes.csv sono trascritti solo i dati puntuali di controllo accessibili sul web. Il download diretto di ETF.capital ha restituito 403. Nessun prezzo di quella fonte è stato ammesso per un'uscita. I tentativi non riusciti restano visibili. Le pagine SQL incomplete vengono respinte. Le richieste ristrette di fast.py e small.py sostituiscono le interrogazioni ampie fallite. Le risposte HTML grezze non sono redistribuite.

Per una nuova acquisizione usare una copia pulita, separata dalla consegna, senza precedenti registri di rete. Conservare private/web per le risposte. Eseguire collect.py con gli argomenti chart e vintages in due chiamate distinte, alt.py con us ed eu, poi fast.py, small.py, windows.py e validate_june.py. I collegamenti esterni e il contenuto della revisione corrente possono cambiare. Per ricostruire la stessa estrazione occorrono le risposte corrispondenti alle impronte registrate. La replica autonoma usa direttamente i dati elaborati congelati nel pacchetto.

```bash
export PYTHONPATH=..:../b01:../d01
export POLARS_MAX_THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python usa.py
python europe.py
python units.py
python revision.py
python june.py
python sensitivity.py
python audit.py
python replay.py
python chart_e.py
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q test_e.py > results/tests.txt && python gate_e.py
python gate_e.py --require-02
```

Gli output JSON sono ottenuti dai dati. I test di regressione verificano i conteggi della versione consegnata. Eventuali nuovi dati che cambiano i risultati richiedono una verifica delle differenze prima di aggiornare gli esiti.
