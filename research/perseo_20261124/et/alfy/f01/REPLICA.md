# Riproducibilità di F2

## Verifica autonoma

Alfy_01F.zip include risultati aggregati, Parquet privati di ammissioni, caratteristiche, target e punteggi per data, differenze F1/F2 e copie puntuali necessarie ai controlli. F1 resta invalidata. Il repository Test contiene codice, documentazione e risultati di sintesi. La verifica autonoma dell'archivio può essere eseguita senza ricontattare nessun fornitore. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, PyArrow 25.0.1 e pytest 9.2.0.

```bash
sha256sum --quiet -c SHA256.txt
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q test_delivery.py
python gate_f.py --verify
python gate_f.py --require-02
```

L'ultimo comando deve arrestarsi con codice 2. Un controllo dell'integrità riuscito lascia sospesa la fase ufficiale. Le impronte di gate01F riguardano il codice e le sintesi, il manifesto completo copre anche i dati privati. Il comando di verifica usa i percorsi relativi alla cartella estratta. Preservare i file consegnati, compresi i log.

## Ricostruzione delle stime

Per ripetere le stime usare una seconda copia. Nella radice di Alfy estrarre il contenuto della fase 00/01 con src, config.yaml, tests e results. Sotto questa radice estrarre le fasi 01B, C, D, E e F nelle rispettive cartelle b01, c01, d01, e01, f01. Impostare ARCHIVE_DIR sulla cartella degli ZIP originali, incluso Alfy_01D.zip. Conservare tutti i nomi e le versioni. Il codice della fase 00 e le sue impronte sono necessari. Gli script di acquisizione non servono per la replica sulle copie salvate.

Usare le versioni bloccate dell'ambiente 00 con SciPy 1.17.0, scikit-learn 1.8.0, Polars 2.2.0, exchange-calendars 4.13.4 e PyYAML 6.0.3. Aggiungere LightGBM 4.6.0 e matplotlib 3.10.8. Esecuzione dalla cartella f01 in un ambiente separato senza ottimizzazione Python che rimuova le asserzioni.

```bash
set -euo pipefail
export PYTHONPATH=..:../b01:../d01
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export POLARS_MAX_THREADS=4 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
python noise_f.py
python -m pytest -q ../tests/test_causal.py test_pre.py
python build_f.py
python evaluate_f.py
python compare_f.py
python diagnostics.py
python robustness.py
python chart_f.py
python -m pytest -q test_delivery.py
```

La sequenza si arresta su errore. I file precedenti al calcolo di F2 necessari per il confronto sono in private/F1_labels.parquet e private/F1_invalidated.csv. I registri delle interrogazioni e le copie storiche abbinate sono in results e private/web. Per nuove acquisizioni usare una cartella separata con collect_f.py, additional.py, verify_events.py e sources_f.py. I servizi possono cambiare e le risposte attuali non sostituiscono le copie datate. Non riscrivere il registro F2 con nuove risposte.

I confronti primari riguardano i valori, i calendari, le matrici di ammissione e gli esiti delle soglie. I tempi nei log e i byte dei Parquet rigenerati possono dipendere dalla piattaforma. Se il controllo del rumore o del codice fallisce, fermarsi prima dei dati reali. Lo stato ufficiale è separato dagli esiti sperimentali.

## Dizionario delle uscite

- results/signal.csv e signal.json hanno una riga per mercato, versione, H e punteggio. Il benchmark mom63 è comune ai due target. n indica le sezioni ammissibili. rank_ic, icir, hit, t e p riguardano l'IC. delta, t_delta e p_delta confrontano sulla stessa sezione con il momentum. I suffissi holm indicano i valori corretti. full_n e full_ic si riferiscono agli esiti completi. Nessuna riga è ufficiale.
- Il file paired confronta le versioni per modello e orizzonte. common_IC ricalcola il confronto sui titoli comuni. Le valutazioni complete e gli anni sono controlli di sensibilità successivi. Nessun iperparametro viene scelto tramite questi controlli.
- La chiave privata per le caratteristiche è mercato, sid, view, asset. sid è l'indice di seduta nel calendario del mercato. Per i target si aggiunge H. maturity è la data prevista di fine del possesso e exit la data effettiva usata per l'esito. La predizione resta separata dai dati futuri. Le distribuzioni di chiusura sono tracciate in final_payments.csv e i rendimenti modificati in changed_labels.csv.
- I registri delle richieste possono contenere errori HTTP o copertura nulla. Contano soltanto le risposte verificate. Gli archivi precedenti rimangono indispensabili per ricreare i pannelli completi.
