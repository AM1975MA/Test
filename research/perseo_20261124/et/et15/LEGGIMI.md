# Perseo · Ripetere le prove ET15–ET17

[Rapporto con i risultati](Perseo_ET15_ET17.md) · [Tabella per ETF](Perseo_ET15_per_ETF.csv) · [Protocollo iniziale](Protocollo.md) · [Prove sui residui](Estensione_residui.md)

Ricerca privata su archivi congelati. I file non eseguono operazioni di mercato. La scheda iniziale è stata salvata prima delle prove di strategia, dopo il controllo degli input e la replica della stima Freno ereditata. La famiglia residua è stata aggiunta dopo la prima lettura del modello a volatilità totale. Le diagnosi successive sono identificate nella scheda.

## Riproduzione

Dalla cartella et15 estratta in una copia di lavoro, su Linux con Python 3.12.16 e dipendenze in requirements.txt, eseguire i comandi seguenti. La replica sovrascrive i risultati, la tabella e il rapporto nella copia. Non richiede connessione a dipendenze installate. Per il solo controllo contabile degli archivi usare il comando python3 -B code/verifica.py.

```sh
sha256sum -c SHA256SUMS
python3 -m venv ../ambiente-et15
. ../ambiente-et15/bin/activate
python3 -m pip install -r requirements.txt
sh replica.sh
sha256sum -c SHA256SUMS
```

Le simulazioni usano fino a sei processi e un thread per libreria numerica. Le repliche nello stesso ambiente coincidono. In ambienti differenti gli ultimi decimali e le impronte possono variare. Le frasi di sintesi e le verifiche di cardinalità sono riferite al campione archiviato. Per dati nuovi vanno rivisti il calendario, i riferimenti, le verifiche di numerosità e i testi. Non usare il generatore del rapporto come produttore di indicazioni operative.

## Archivi

La cartella dati contiene le tre griglie di ET14, i piani già determinati e le serie del controllo estratte dal pacchetto precedente. ORIG e la catena di selezione restano fermi. La stima del Freno è ricalcolata. La variabile distanza modifica soltanto lo stop giornaliero dalla chiusura precedente. La protezione TRAIL_PROFIT sui guadagni accumulati e il calendario di revisione rimangono quelli del rispettivo controllo.

Il file per ETF usa il punto e virgola, decimali italiani e valori espressi in percentuale. Si riferisce alle effettive posizioni del conto E14 a costi normali su D2 subito prima dello stop. Ogni riga identifica una combinazione paniere–ticker. I conteggi per giorno possono includere due ETF nella stessa seduta. Una differenza di eseguito significa vendita aggiunta o evitata oppure prezzo cambiato. Le colonne delle medie escludono le giornate di allerta o Freno attivo. Un ETF con zero sedute comparabili mantiene le celle prive di stima vuote.

I file tecnici in results sono CSV con frazioni decimali, eccetto gli archivi NPZ. Le estensioni .gz identificano CSV compressi con gzip. I suffissi _R indicano le prove di volatilità residua. Il suffisso _moto indica i controlli sui gradi di libertà e _sens le perturbazioni delle barriere. Per ogni prova base significa 15 punti base per lato più 1 per ordine, cost 30 punti base più 1, lag una seduta di ritardo, joint combina ritardo e costi maggiorati più ulteriori 10 punti base già incorporati nel prezzo di vendita degli stop. Ogni conto parte con 10.000 unità monetarie nel 2020. Il CAGR e il capitale normalizzato sono misurati dall'apertura del 3 gennaio 2022.

| File o gruppo | Lettura |
|---|---|
| conti, scarti, criteri | CAGR, calo massimo mdd, peggior seduta worst1 e media del peggior 5% es5. screen confronta con UNICA e F7. add_base e add_min sono differenze rispetto a E14 |
| serie, ordini, stop | Patrimonio prima degli eseguiti di apertura, movimenti con segno, stato di rilascio, riacquisto, eventuale stop ulteriore |
| anni in annuali, mesi | Rendimenti composti tra le prime aperture e log rendimenti mensili |
| intervalli, concentrazione, R_intervalli, R_concentrazione | Famiglie separate. La colonna trim_log elimina i tre contributi mensili relativi più favorevoli. Intervallo mancante per scarti costanti |
| posizioni, copertura, ticker, previsione | Misure giornaliere, condizioni di applicazione e diagnostica della perdita quantilica. In ticker le medie tecniche riguardano tutti i giorni adattivi disponibili, anche fuori dal conto. La tabella italiana usa soltanto le posizioni detenute |
| storico_esiti, decisioni, effetti | Informazioni mature per i due limiti economici, eseguiti diversi rispetto a E14 e conseguenze di cambiare solo quel titolo e quel giorno. Le righe di effetti riusano il calcolo quando più regole propongono la stessa distanza |
| rientri, sintesi_rientri, attesa | Decisioni individuali E14 e differenze del rinvio rispetto al riacquisto nativo. Il minimo è relativo al conto all'apertura iniziale. La ricaduta usa le cinque sedute a partire dal riacquisto |
| controlli_moto, sensibilita, regressioni | Controlli successivi, differenze sul conto e verifica puntuale della regressione dei rendimenti sul tempo |
| repliche, prefissi, prefissi_R, verifica | Parità con i quattro controlli storici, simulazione a storia troncata e verifica dagli ordini dell'intero archivio |
| D2, storico, severo | Stime mensili, parametri, segnali condizionati del Freno e attraversamenti |

Nella perdita quantilica la colonna explained ha significato di quota spiegata quando si rimuove il moto stimato o il benchmark. Negli altri casi è solo un confronto dei quadrati delle scale. Il dato sotto forma di frazione va moltiplicato per 100 per esprimerlo in punti percentuali. La presenza dei dati storici e le repliche sullo stesso campione non sostituiscono una verifica prospettica.
