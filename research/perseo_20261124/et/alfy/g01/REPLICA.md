# Verifica dei risultati e replica

## Controllo autonomo dello ZIP privato

La consegna privata include i file di controllo in Parquet, rapporti, codice, tabelle CSV/JSON, impronte, maschere di riferimento e la matrice delle stime puntuali. Non serve accedere a servizi esterni per controllare i risultati salvati. Estrarre il file in una nuova directory. Eseguire i comandi da quella directory, con Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, PyArrow 25.0.1 e pytest 9.2.0.

```bash
sha256sum --quiet -c SHA256.txt
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q verify_g.py
python gate_g.py --verify
python gate_g.py --require-02
```

L'ultimo comando restituisce 2 perché ALFY-02 ufficiale resta chiuso. L'esito positivo degli altri controlli certifica la coerenza interna della consegna. L'archivio privato mantiene il dettaglio strumento per strumento per il confronto principale, il momentum e i rispettivi rendimenti, con i target separati dagli input nella costruzione. Per rieseguire la stima dei modelli occorrono i pannelli delle fasi precedenti. Il repository Test conserva codice e risultati aggregati.

## Ripetizione della stima integrale

Usare una seconda copia. Estrarre Alfy_01C.zip in una cartella vuota. In tale cartella la radice alfy contiene già il codice 00, la configurazione, i test, i risultati originali, b01 e c01. Conservare anche i file originali con le impronte di 01C. Estrarre Alfy_01B.zip in alfy/b01 in modo da avere results con le liste settimanali. Estrarre i contenuti di Alfy_01D.zip, Alfy_01E.zip e Alfy_01F.zip rispettivamente in alfy/d01, alfy/e01 e alfy/f01. Usare alfy/g01 per il pacchetto della presente prova. Impostare ARCHIVE_DIR sul percorso assoluto che contiene lo ZIP originale Alfy_01D.zip. Non sostituire i file F2 validati. Usare Linux e le dipendenze in alfy/pyproject.toml e uv.lock con LightGBM 4.6.0 e matplotlib 3.10.8. Se si ripetono gli scaricamenti storici occorre anche openpyxl 3.1.5.

Prima di procedere controllare le impronte dei pacchetti estratti. Le parti b01 e c01 compresse in 01C sono utili per ricostruire gli script originali. Dal pacchetto 01F non sono ricostruibili da soli tutti gli archivi intermedi delle fasi precedenti. Qui le due anagrafiche critiche, db.parquet e xeta.parquet, sono state ricostruite e confrontate con le impronte registrate in 01E. Sono incluse nella cartella private insieme a xeta_mask.npz e xlm.parquet. La replica usa queste copie per evitare dipendenze dalla rete.

Dalla cartella alfy/g01 eseguire senza ottimizzazioni che disattivino le asserzioni Python. Il processo di ricostruzione consuma più memoria del controllo autonomo. I processi condividono in sola lettura le matrici dei prezzi tramite fork. Su macchine con poca memoria ridurre i processi concorrenti prima di una nuova esecuzione e documentare il cambiamento.

```bash
set -euo pipefail
export PYTHONPATH=..:../f01:../b01:../d01
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export POLARS_MAX_THREADS=4 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
python noise_g.py
python -m pytest -q ../tests/test_causal.py preflight_g.py | tee results/preflight.txt
python replicate_g.py
python run_g.py XETRA build
python inspect_g.py EU
python run_g.py XETRA evaluate
python run_g.py USA build
python inspect_g.py USA
python run_g.py USA evaluate
python compress_g.py
python compare_g.py TR EU USA merge
python delivery_g.py prepare TR EU USA compare
python chart_g.py
python -m pytest -q verify_g.py
```

La sequenza riproduce le due fasi del confronto USA. Nella prima esecuzione il controllo di valori estremi a 100.000 ha interrotto la costruzione iniziale. replicate_g.py ricostruisce la traccia di riferimento e verifica l'identità di F2 al milione senza addestrare alcun modello USA sulle soglie alternative contestate. La seconda fase applica l'esclusione ex post di integrità dichiarata in QUARANTENA.md, con nuova stima di tutte le cinque soglie. I modelli europei sono gli stessi in entrambe le analisi. I tempi, la concorrenza, l'ordine dei file e le versioni di piattaforma possono influire sui byte dei nuovi log. Confrontare i calendari, gli ID e i valori numerici dei risultati in una cartella separata.

## Ricostruzione opzionale delle anagrafiche

Per confrontare le fonti pubbliche con le versioni storiche archiviate, su un'altra copia, eseguire fetch_refs.py, references_g.py monthly weekly delta e xlm_g.py. Il primo programma usa gli URL di b01 e c01. Tutti i 499 documenti richiesti devono coincidere con le impronte precedenti. Il catalogo mobile ESMA dei delta cambia anche per le pubblicazioni successive alla prova. Si richiede la corrispondenza di tutti i nomi e delle date nelle quattro finestre utilizzate, oltre alle impronte dei relativi documenti. Nessun aggiornamento dal vivo modifica i prezzi per la prova consegnata.

## Guida ai dati

| File | Significato |
|---|---|
| results/comparison.csv e .json | 60 casi del modello di interesse. La chiave è market, view, H, adv |
| results/signal.csv e .json | 420 righe per tutti i punteggi. n indica le date valutate. delta indica il vantaggio rispetto al momentum della stessa soglia |
| results/paired.csv | Differenze di Rank IC fra soglia e milione sulle date comuni. Le colonne common ripetono il calcolo sul sottoinsieme comune di ETF |
| results/costs.csv | Costi sul paniere, sui primi dieci, sui titoli comuni e sui nuovi ingressi. I costi OHLC sono per lato. XLM è in punti base per andata e ritorno |
| results/paired_cost.csv | Differenze tra medie per data dei costi sui primi dieci, con almeno cinque o tutti e dieci gli strumenti coperti in entrambe le versioni |
| results/breadth.csv e annual_breadth.csv | Mediane pre e post cloni, perdite e ingressi, intersezione sull'unione, numerosità e scarti |
| results/impact.csv e replication.csv | Scarto dopo quarantena e confronto dei 21 file antecedenti con F2 |
| results/quarantine.csv | Presenze originarie delle serie escluse, incluse le date di addestramento. Le versioni possono condividere una data |
| results/years.csv e folds.csv | IC per anno e intervalli di training e test |
| private/ic.parquet e daily.parquet | Punteggi per data, sezioni previste, scarti e ammissibilità |
| private/<soglia>/*_validation.parquet | Punteggi necessari alla ricostruzione indipendente di Rank IC e costi, compresi gli esiti mancanti |
| private/<soglia>/*_outcomes.parquet | Target di addestramento e valutazione. sid è l'indice nel calendario locale con origine nel 2019 |
| results/noise.csv e seeds.csv | Test su 100 simulazioni e risultati puntuali delle repliche. Il controllo positivo oracle non è un modello |
| results/gate01G.json | Controllo di stato e autorizzazioni della linea ufficiale |

Le matrici complete per l'addestramento sono generate in Parquet per ogni soglia. Lo ZIP conserva le informazioni comuni in forma deduplicata e le verifiche di scoring. I file grezzi di mercato delle fasi precedenti restano nei rispettivi archivi.
