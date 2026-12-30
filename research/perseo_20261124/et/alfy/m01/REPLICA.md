# ALFY-01M · Verifiche riproducibili

Python 3.12 con asserzioni attive, versioni fissate in requirements.txt. Il pacchetto privato contiene dati derivati, elenco delle chiavi dell’universo e simulazioni. GitHub Test contiene codice, impronte, piani ed esiti aggregati. Non sono inclusi gli archivi di mercato grezzi. Nessun programma autorizza i test economici.

## Controllo privato senza rete

Estrarre Alfy_01M.zip in una cartella vuota. Eseguire dalla sua radice.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c SHA256.txt
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q verify_m.py
python gate_m.py
```

Attesi nove controlli superati e STOP_NOISE. I comandi `python gate_m.py --market`, `python gate_m.py --require-02` e `python gate_m.py --require-03` escono con codice 2. Gli otto controlli della precedente L sono documentati in results/replica.txt. I nove di M verificano la riproducibilità del fallimento e le regole sulle fonti. Il loro superamento lascia chiuso lo stadio.

In una copia di lavoro, `python audit_noise.py` ricostruisce le estrazioni con gli stessi semi e confronta le decisioni sintetiche, `python attribution_m.py` decompone il rapporto di Sharpe, `python coverage_m.py` rigenera gli abbinamenti e `python dashboard_m.py` crea il rapporto e il CSV. Lo script originale `noise_m.py` si arresta intenzionalmente con AssertionError dopo aver scritto il campione iniziale. Non intervenire sui semi e non sostituire i risultati congelati con nuovi campioni. Per riprodurre le 12 configurazioni grafiche eseguire `python check_html.py` con Chromium disponibile in Playwright o con CHROME impostato sul percorso dell’eseguibile.

## Fonti e versioni

Per ricostruire gli input dai dati a monte occorrono gli archivi privati dei cicli B, I e K e accesso ai documenti pubblici SEC. In una cartella di lavoro separata creare cache, private e results, poi eseguire sec_get.py, sources_m.py, edgar_m.py e coverage_m.py --archive. sec_get.py scarica gli intervalli del file che contengono le tabelle di fondo e i metadati. Verificare che siano presenti tutti i 28 trimestri archiviati, con impronte e date di ultima modifica uguali a results/nport.csv. Un archivio aggiornato va tenuto separato. Le serie ETF vengono riconciliate con gli identificativi N-CEN pubblicati nella versione disponibile al segnale. La replica da file privati usa i dati derivati congelati e non dipende dalle future revisioni SEC.

Nel CSV di riepilogo, sample indica original, replica o pooled. H conta le sedute, n i cammini, mean la media della statistica, p il valore bilaterale e holm la correzione per otto verifiche. La colonna stop individua la singola riga che causa l’arresto della famiglia. I risultati di copertura sono calcolati prima di caricare esiti di mercato. Le quattro date USA mensili sono solo potenziali e non vengono usate per una statistica di performance.
