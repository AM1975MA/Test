# Verifica di Alfy 01K

30 dicembre 2026 · [Piano](PIANO.md) · [Conferma sul rumore](CONTROLLO.md) · [Protocollo per la lacuna europea](RACCORDO.md) · [Risultati](README.md)

## Replica privata senza rete

Estrarre Alfy_01K.zip in una cartella vuota. Eseguire i comandi alla radice con Python 3.12 e dipendenze in requirements.txt. Per le verifiche di base bastano NumPy, pandas, SciPy, scikit-learn, PyArrow e pytest. Mantenere attive le asserzioni.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 POLARS_MAX_THREADS=4
sha256sum --quiet -c SHA256.txt
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q verify_k.py
python replay_k.py
python gate_k.py
```

I 19 controlli verificano anche i blocchi di avanzamento. I comandi gate_k.py --require-02 e --require-03 restituiscono 2. La replica ricalcola da pannelli e previsioni inclusi cinque serie di quattro tabelle e le due prove sugli spread. Scrive in un'area temporanea e confronta i 22 risultati con le tabelle archiviate. Per il controllo facoltativo del rapporto impostare CHROME al percorso di Chromium ed eseguire check_dashboard.py. Il test copre 12 impostazioni per larghezza, 390 e 1220 pixel.

Il pacchetto contiene i pannelli derivati privati, le variazioni di prezzo e le misure aggregate necessarie. I book grezzi, i numeri di conto e le credenziali non sono inclusi. Il repository Test contiene codice e dati aggregati. Per ricostruire la selezione a partire dalle fonti servono anche gli archivi precedenti e le fonti originali disponibili alla data della prova. Gli scaricamenti successivi possono restituire versioni diverse o non essere più disponibili.

## File e interpretazione

- Alfy_01K.csv e Alfy_01K.json riportano 12 righe. Le quantità economiche sono pb per intervallo, esclusa la rotazione espressa come frazione dei nomi sostituiti. Le colonne history e same indicano date valide per ogni coppia o comuni a tutti i metodi. Le colonne y2022_24 e y2026 sono sottoinsiemi dello storico, new identifica l'estensione congelata, repaired il recupero del 18 dicembre a previsioni fisse e corrected le correzioni XESC ed EPI senza recupero intraday.
- I file per periodo contengono metriche, IC, contrasti e sensibilità. Il periodo identity comprende il solo raccordo XESC. Le correzioni non sostituiscono il confronto congelato. La selezione di un ETF senza esito disponibile non genera né rendimento zero né un nuovo componente. Sono richiesti almeno l'80% di copertura, dieci esiti nell'universo e tutte le dieci posizioni di ciascun metodo per includere una coppia.
- Gli IC sono correlazioni di Spearman per data con i rendimenti lordi successivi. Le colonne select descrivono indicatori binari di appartenenza. In attribution le colonne center, peer e inside rappresentano in punti percentili lo scarto dalla media dell'universo, la componente dovuta al gruppo e lo scarto dal gruppo. La scomposizione è descrittiva e successiva all'analisi primaria.
- Primo ordine e chiusura finale inclusi. Il nozionale di 1.000 per nome viene ripristinato ad ogni apertura. Per i nomi comuni si scambia solo la differenza di valore, con una commissione di 1 unità anche sulle piccole variazioni. La componente variabile vale metà spread pieno per lato. Lo spread usa le ultime 21 coppie ammissibili su 42, con esclusione degli stacchi. La griglia cambia solo la componente variabile e il costo fisso, separatamente. Una variazione di 1 punto base equivale a 0,01 punti percentuali di rendimento.
- La statistica t usa la serie temporale delle differenze, errori Newey–West con tre ritardi e correzione finita. Intervalli nominali al 95%. Holm a due code sui 12 CP−MP storici e a parte sugli altri 108 contrasti. La colonna holm_other governa i secondari. I p grezzi su poche osservazioni aggiuntive sono descrittivi e non autorizzano scelte. Nessuna annualizzazione o metrica di portafoglio ufficiale in questa fase.

## Percorso di ricostruzione completa

Usare una copia di lavoro. Conservare separatamente i file originali e verificare le impronte prima di confrontare le versioni. Il codice si attende le cartelle affiancate d01, f01, g01, i01, j01 e src, oltre a k01. Fonti precedenti in [J](../j01/REPLICA.md) e [I](../i01/REPLICA.md). Gli intermedi di I comprendono cache/rebuild per le due matrici giornaliere e i pannelli TR ed EU e cache/screen per i pannelli USA. La precedente verifica di J è documentata in results/replica.txt e results/parent_manifest.txt.

```bash
mkdir -p cache results private
python null_k.py
python confirm_k.py
python evaluate_k.py
python attribution_k.py
python prices_k.py
python extension_k.py extend USA EU
python extension_k.py score USA EU TR
sha256sum --quiet -c results/frozen.txt
python extension_k.py labels USA EU TR
python -c "from evaluate_k import *; evaluate(pd.concat([pd.read_parquet(P/f'{m}_new.parquet') for m in MARKETS],ignore_index=True),'new')"
python gap_k.py
python repair_k.py
python second_k.py
python compare_k.py
python identity_k.py
python cash_k.py
```

In alternativa all'acquisizione dei prezzi ripristinare i due appendici NPZ con extension_k.py restore USA EU, conservando i file di origine. Per il controllo dei prezzi annuali XESC e XUKS, i file in cache sono del periodo dal 2019 al 2 novembre 2026. Yahoo Chart fornisce OHLC, volumi ed eventi. Nelle cartelle private si trovano URL e impronte delle risposte. Il confronto USA usa [DoltHub](https://www.dolthub.com/repositories/post-no-preference/stocks) con ricerche spezzate in gruppi. Le ulteriori richieste storiche sui cinque titoli già esclusi non hanno restituito i dati nel tempo disponibile. Non sostituire i titoli mancanti. Prima di ritentare le richieste su un'altra versione usare una cache vuota.

Il raccordo esige almeno 8 delle ultime 10 sedute, scarto mediano dei prezzi ≤0,5%, ultimo ≤1% e volumi ≤25%. STRESS restringe a ≤0,1% sul prezzo mediano e ≤5% sui volumi oltre ai vincoli preesistenti. Frazionamenti osservati e anomalie interrompono la continuità. Il campione è chiuso agli ammissibili al 2 novembre prima dei cloni. Stime da dati pubblicati retrospettivamente possono omettere uscite o rettifiche. Finestra di 252 rendimenti, filtro ADV21, cloni con correlazione su 63 sedute sopra 0,98 e gruppi gerarchici a 0,80 ricalcolati al segnale. La replica verifica il massimo ADV per gruppo di cloni, le feature su prefissi e gli istanti di ingresso e uscita.

Il nuovo modello usa Ridge con alpha 1.000 e LightGBM Huber deterministico, seme 42, profondità 3 e 40 alberi. Media dei ranghi, stessi parametri di riferimento e stesso calendario a passo H. Addestramento fisso per mercato, filtro e orizzonte con etichetta residuale maturata entro il taglio e almeno H sedute di embargo. I numeri delle sessioni e i limiti sono nei tre file folds. Il target ricalcolato nell'estensione serve solo alla valutazione economica lorda, senza riaddestrare sui risultati.

## Rilevazioni di mercato

[NYSE Arca e master](results/us_sources.csv) · [NYSE Texas](results/texas_sources.csv) · [File differiti Deutsche Börse](results/eu_sources.csv). I dati per sede non garantiscono eseguibilità del singolo ordine. I due giorni europei sono esterni allo storico. Gli orari sono locali. In Europa si conserva la prima coppia valida per minuto, distinguendo il libro ordinario, il retail e Tradegate in fase SIAU. In USA si prende l'ultimo aggiornamento al più tardi al secondo indicato, con condizioni regolari e master ETF. Esclusi aggiornamenti anteriori all'apertura USA, età oltre 60 secondi, book incrociati e lati mancanti.

```bash
g++ -O3 -std=c++17 -o cache/book book.cpp -lz
for file in ../j01/cache/EQY_US_TAQ_*_BBO_*.gz
do
  cache/book "$file" > "cache/$(basename "$file").csv"
done
python retrieve_eu.py --days 2026-12-29 2026-12-30
python euro_k.py
python opening_k.py USA EU fit
python export_k.py
python dashboard_k.py
```

La raccolta separata per singolo giorno si esegue dopo la pubblicazione, con una lista valida per quella data. La lista inclusa è la coorte sperimentale, non una certificazione futura delle appartenenze. Il comando non invia ordini, non attiva automazioni e non sovrascrive i risultati già marcati DONE.

```bash
python collect_k.py --day 2026-12-29 --root collection
python collect_k.py --day 2026-07-01 --us ../j01/cache --root collection
```

Per gli USA servono il master giornaliero e tutti i canali locali nel formato della prova. Verificare calendario e autorizzazioni per altre date. Le verifiche di raccolta usano una coorte fissa diversa dall'insieme di titoli ammissibile nella prova sui costi. Per la stima AR, mediana e Ridge si usano solo variabili precedenti alla rilevazione. La Ridge opera su logaritmi di volatilità, ADV, prezzo, ampiezza giornaliera e stima AR. Le tabelle distinguono anche gli strumenti osservati o assenti nel training. Una verifica su singola data non misura l'errore nel tempo.
