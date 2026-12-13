# Replica HF01

La [scheda congelata](../../../docs/perseo/esperimenti/HF01_20261213.md) identifica i due archivi personali con il loro SHA-256. Per i modelli, [models.json](models.json) registra la revisione e le impronte di ciascun peso e della configurazione. Il codice non scrive negli archivi. La cartella pubblica contiene risultati derivati. Servono gli originali per rigenerare gli ingressi e il dettaglio per simbolo.

## Preparazione

Usare Linux, Python 3.12 e un ambiente dedicato. Dopo aver controllato gli SHA-256, estrarre i pacchetti in due directory diverse. PERSEO_Q contiene inputs, strategia, studio, sviluppo e prova. PERSEO_ARC contiene studio/rank_study.py e studio/risultati. Se manca inputs in questa seconda estrazione, collegarla a PERSEO_Q/inputs. PERSEO_WEIGHTS indica una cartella separata dai sorgenti. Sostituire i tre percorsi di esempio. Lanciare i comandi da una copia pulita della cartella HF01.

```bash
export PERSEO_Q=/dati/Q
export PERSEO_ARC=/dati/archivio
export PERSEO_WEIGHTS=/dati/modelli
test -e "$PERSEO_ARC/inputs" || ln -s "$PERSEO_Q/inputs" "$PERSEO_ARC/inputs"
python3.12 -m venv /tmp/perseo-hf01
source /tmp/perseo-hf01/bin/activate
python -m pip install --no-deps -r requirements-lock.txt
python -m pip install --no-deps --index-url https://download.pytorch.org/whl/cpu torch==2.10.0+cpu
python -m pip install --no-deps 'git+https://github.com/LGAI-Research/EXAONE-Forecast.git@1ef132e6db6636bf518384946b0b966cda2fd396'
python -m pip install --no-deps 'git+https://github.com/DataDog/toto.git@1d3e1c97ccf615016d38fe910602c905ae31fbb7#subdirectory=toto2'
bash run.sh
(cd results && sha256sum -c SHA256SUMS)
```

Per l'uso dei pesi verificare i rispettivi termini. [EXAONE Finance](https://huggingface.co/LG-AI-Research/EXAONE-Forecast-for-Finance-1.0) limita i pesi alla ricerca e alla didattica non commerciali. Vedere anche [Chronos-2 Synth](https://huggingface.co/autogluon/chronos-2-synth), [Toto 2,5B](https://huggingface.co/Datadog/Toto-2.0-2.5B) e [Toto 313M](https://huggingface.co/Datadog/Toto-2.0-313m). Il programma scarica i file mancanti e verifica tutte le impronte prima dell'inferenza. Durante la ricerca i file sono stati acquisiti dalle stesse revisioni con trasferimento in blocchi e verificati localmente.

L'esecuzione ha usato CPU, FP32 e Torch 2.10.0+cpu. Il pacchetto di Toto dichiara Torch almeno 2.14. La versione provata è quindi fuori dalla configurazione dichiarata. Il caricamento dei tensori è stretto. Per Toto 2,5B la creazione dei livelli lineari avviene senza allocare una seconda copia dei pesi. I tensori effettivi vengono caricati su CPU dal file safetensors. Si usano le sedute congelate P01. L'ambiente di inferenza non rigenera calendari. Il file delle dipendenze documenta le versioni di calcolo. Questa sequenza di installazione pulita è una procedura di replica, non un secondo ambiente collaudato. Piccole variazioni numeriche sono possibili con altre CPU, librerie o dimensioni dei lotti.

## Percorso dei risultati

- **setup_data.py, inference.py, models.py** producono gli ingressi e i quantili. Il giorno di decisione resta escluso dalla finestra, fino a 256 chiusure finite e positive. Le serie brevi sono allineate a destra, con mancanti a sinistra. Il modello prevede la chiusura relativa a 21 sedute, mentre gli esiti usano le aperture effettive.
- **controls.py, fit.py, prefix.py** replicano F7, UNICA, T2 e R01. Verificano la parità e la maturazione, ricostruiscono gli ingressi troncati e ripetono i fit dopo la rimozione delle etichette future. Il test di prefisso è condizionato al pannello, ai piani e agli standardizzatori originali congelati.
- **prediction.py** misura ogni previsione su una sola sezione per mese. Per IC e utilità il guadagno è variante meno riferimento. Per MSE è riferimento meno variante. Il costo incrementale sullo stato comune si sottrae una volta. Si mantengono le date senza cambio. Gli intervalli usano una sola maschera comune, lasciando i buchi sulla griglia durante il ricampionamento. I confronti col rendimento zero e con la media locale usano il MSE in rendimento frazionario al quadrato. I punteggi relativi R01 non hanno MSE di livello.
- **portfolio.py, evaluate.py** ricostruiscono ogni percorso autonomo, le omissioni e le bande economiche. Gli attriti effettivi sono quelli registrati sugli eseguiti. Le bande riguardano il differenziale logaritmico mensile moltiplicato per 12, distinto dalla differenza tra CAGR. Le bande di sensibilità sono calcolate separatamente. La dispersione nulla sospende il giudizio.
- **d2.py** è un controllo supplementare successivo alla registrazione. Le 112 correzioni Q1 D2 entrano nelle etichette e nei percorsi di esecuzione. Punteggi, stime e addestramento restano quelli di HF01. I 24 controlli F7 e UNICA di Q sono confrontati sui dati corretti. Questo controllo non entra nel calcolo delle soglie del test principale.
- **publish.py, dashboard.py** esportano le tabelle e la vista interattiva locale. I codici dei titoli negli eseguiti e nelle posizioni sono sostitutivi. La chiave row collega origini, previsioni e punteggi. Per i prezzi e le quantità complete usare i registri rigenerati in tmp. Nella copia pubblica i valori giornalieri e gli importi degli eseguiti sono arrotondati a sei decimali dopo la riconciliazione. Nessun file contiene l'elenco dei prezzi originali.

I file CSV compressi si aprono con pandas.read_csv. In results le sigle chr, exa, large, toto, mix identificano rispettivamente Chronos-2 Synth, EXAONE Finance, Toto 2,5B, Toto 313M e i tre principali. I prefissi T2_ e R01_ identificano l'aggiunta delle caratteristiche al rispettivo modello. La variante diretta mix media le mediane. Le versioni arricchite mix usano sette ingressi. I risultati contengono le alternative non idonee e le date senza azione.

I file temporanei sono privati e destinati a una sola replica. Usare una nuova cartella di lavoro se cambiano gli archivi o il codice. Il calcolo può essere ripreso a parità di dati e motore tramite la cache locale delle singole varianti. Evitare Python ottimizzato, che disabilita le asserzioni.
