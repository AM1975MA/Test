# ALFY-01L · Replica e definizioni

30 dicembre 2026 · [Piano](PIANO.md) · [Controllo iniziale](CONTROLLO.md) · [Diagnosi successiva](DIAGNOSI.md) · [Esito](README.md)

## Replica privata offline

Estrarre Alfy_01L.zip nella cartella vuota l01. Usare Python 3.12 con asserzioni attive e le versioni di requirements.txt. L’analisi da pannelli derivati richiede NumPy, pandas, SciPy, scikit-learn, PyArrow e pytest. Il cruscotto funziona senza rete. Solo il collaudo grafico richiede Playwright e Chromium.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 POLARS_MAX_THREADS=4
sha256sum --quiet -c SHA256.txt
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q verify_l.py
python replay_l.py
python checks.py
```

Attesi 8 test superati e 14 tabelle replicate, oltre alle previsioni e alla decisione. La replica usa una cartella temporanea e conserva il pacchetto. I comandi `python checks.py --require-02` e `python checks.py --require-03` devono uscire con codice 2. Per il controllo visivo eseguire `python check_dashboard.py`, con CHROME impostato sul percorso dell’eseguibile se necessario. Sono provate 24 combinazioni alle larghezze di 390 e 1220 pixel.

## Livelli di riproducibilità

- Nel pacchetto privato sono presenti proposte, esiti, proventi, previsioni, segnali, scelte, segnalazioni e controlli sintetici. Il repository Test conserva codice, tabelle aggregate e impronte. I dati granulari non sono caricati sul repository.
- La replica controlla le impronte del protocollo e delle prove sul rumore. Ricostruisce modelli e decisioni da proposte ed esiti derivati, poi confronta i risultati. Il confronto numerico usa tolleranza 1e-7 sulle tabelle e 1e-8 sulle previsioni. L’audit risolve separatamente le regressioni su ogni data e ricostruisce entrambi i lati delle sostituzioni.
- Per rigenerare anche il controllo sul rumore usare `python noise.py` seguito da `python confirm.py` su una copia. Non sostituire i risultati originali con nuove simulazioni scelte a posteriori.
- La ricostruzione dell’universo e dei prezzi a monte richiede gli archivi di lavoro privati fratelli i01, j01 e k01, comprese le cache di mercato, non ridistribuite. A parità di versioni, eseguire in una copia nell’ordine `panel.py`, `payments.py`, `models.py`, `evaluate.py`, `diagnose.py`, `audit.py`, `eventcheck.py --archive`, `influence.py`, `dashboard.py`. Verificare sempre gli hash iniziali e le matrici in results/matrix_hash.csv. L’archivio privato da solo non ricostruisce l’universo storico completo da fonti grezze.

## Dizionario

- **Alfy_01L.csv e .json.** Una riga per mercato, filtro e orizzonte H. Il campo mean è il differenziale netto A meno B. n conta le date su cui entrambi sono osservati. scheduled include anche date poi inutilizzabili. disagree conta le scelte diverse. hit misura gli scarti positivi su tutte le date comuni, parità incluse nel denominatore. Le colonne mean_A e mean_B misurano il vantaggio rispetto al mantenimento sulle date disponibili al singolo metodo.
- **Unità.** I risultati economici sono punti base sul capitale teorico di 10.000. Un ticket da 1.000 comporta 2 pb sul capitale per due commissioni da una unità, prima degli spread. Nel cambio a metà occorre liquidare due linee alla fine. L’intensità dello scambio deriva dal nominale iniziale identico, gli importi di acquisto effettivi cambiano per i costi.
- **contrasts.csv.** Stime per campione e contrasto. Un valore mancante indica statistica non definita o prova indisponibile. A-B è primario a 21 sedute, secondario a 5 con famiglia distinta. Holm separato per gli altri 645 confronti definiti. A-B_gross_delta meno A-B_cost_delta dà il netto sui casi comuni. A-B_clean usa esclusioni conoscibili anche a posteriori. A-B_cash riguarda una quota da cassa. R-M e R-M_filtered confrontano i primi per punteggio grezzo, con e senza filtro economico. R adotta la stima di A e M quella di B.
- **Dettagli.** details.csv riporta gli errori previsivi e gli IC. years.csv e subperiods.csv separano periodi. timing.csv include i giorni di attesa. attribution.csv, diagnostic.csv, spread_floor.csv e ic_common.csv distinguono l’incidenza del costo noto, i ranghi costanti e i minimi a pari merito. influence.csv misura la dipendenza da date e gruppi. Le somme servono alla scomposizione aritmetica, non sono rendimenti di portafoglio. events.csv conta righe, anche ripetute fra metodi. Per l’estensione non si trasferiscono automaticamente gli avvisi storici di J.
- **Incertezza.** Errori HAC a 3 ritardi sulle osservazioni valide in ordine temporale con riferimento t bilaterale. Intervalli nominali. Il campo detect80 è un’approssimazione normale conservativa della differenza rilevabile con potenza 80%. dates80_1pb usa la varianza osservata e una soglia di 1 pb. Il numero di ETF non è usato come numero di osservazioni indipendenti. Nessuna deduzione di equivalenza a partire da un esito non significativo.
