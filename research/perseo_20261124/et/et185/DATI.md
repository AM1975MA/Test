# ET185 · Uso dell'archivio privato

Il rapporto HTML alla radice è autonomo. La cartella et185 raccoglie codice e risultati. I singoli eseguiti, i dati dei conti, i segnali e le due tabelle controlli_train e controlli_valid rimangono nel pacchetto privato. Gli altri CSV riportano statistiche aggregate. I rendimenti e i drawdown sono frazioni di unità. Le perdite sono positive. P10 è il decimo percentile, P90 il novantesimo. I costi sono nella valuta del conto. Non sommare importi in valute diverse.

## Riproduzione

Usare Linux con Bash, unzip, sha256sum, g++ con C++17, Python 3.12, numpy 2.3.5, pandas 2.2.3 e zstandard 0.25.0. Eseguire i comandi dalla radice estratta. La prima modalità controlla le impronte e rilegge i risultati dalle matrici. La seconda riparte dai quattro archivi originali elencati nel piano e ricrea in una directory nuova le matrici, gli ordini e gli aggregati. Non utilizza la rete. L'ultima rigenera il rapporto.

```bash
bash et185/replica.sh
bash et185/replica.sh /percorso/archivi
python -B et185/rapporto.py rapporto_rigenerato.html
```

Per replicare da GitHub, predisporre gli stessi quattro input e la cartella et185. Il confronto integrale con gli array privati è attivo quando tmp185 è presente accanto a et185. Le tabelle individuali dei controlli si rigenerano nella nuova directory.

## Convenzioni di lettura

- I file in tmp185 sono archivi NumPy senza oggetti serializzati. train contiene le repliche da 1 a 70 di ogni taglia, valid le altre 30 e in fondo il catalogo con indice 0. Le tre taglie 40, 60 e 80% hanno indici 1–100, 101–200 e 201–300. Gli indici del catalogo sono esclusi dalle statistiche degli altri campioni. In economia la taglia 0 indica l'aggregazione sulle tre taglie.
- conti contiene r e y con assi replica, area (USA, EU, TR), regola (ordine NOMI di metodi.py), scenario (base, cost, lag, joint), indicatore. Le 75 colonne da zero includono CAGR, perdita massima, ordini, stop, costi, rotazione annua, rientri, patrimonio iniziale e finale sui 58 mesi. Seguono CAGR, perdita, ordini, rotazione annua, costi, stop sui 34 mesi, due perdite per le scelte temporali e 58 log-rendimenti da apertura ad apertura. raw riporta CAGR e perdita a 34 mesi e CAGR a 58 senza le integrazioni, scenario base.
- coppie contiene x. Le prime sei colonne sono le caratteristiche, poi esito P, valore V, scarto lordo, mese del piano, mese di maturazione, area, P e V di origine. Seguono indici dei due titoli, giorno di inizio, taglio temporale, apertura dopo il ripristino, peso F7, G per due terzi sul primo o secondo e per tre quarti sul primo o secondo. Giorni in ordinali Python e mesi in ordinali pandas. Le osservazioni non idonee restano mancanti.
- segnali contiene pred e w. pred conserva P e V nelle sei forme origine, metà, comune B, locale T, media H, ricalibrata K, poi i quattro G e i loro errori standard. I pesi w sono quelli del primo titolo prima delle protezioni. L'asse intermedio segue DINAM. Gli archivi indice contengono date e chiavi locali. Gli archivi ordini includono replica, regola, giorno, titolo, quantità firmata, prezzo, costo e indicatore di stop. Si tratta soltanto di simulazioni.
- diffMed è la differenza tra mediane. medDiff è la mediana delle differenze sugli stessi conti. Le colonne lo95 e hi95 sono le bande simultanee. q025 e q975 sono percentili descrittivi del ricampionamento. Gli scarti d'errore negativi sono favorevoli. Le omissioni non simulano strategie che sappiano prevedere il mese migliore.
