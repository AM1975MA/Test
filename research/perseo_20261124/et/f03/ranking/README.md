# F03 · Replica degli alberi e controllo delle parità di F02

## Esito del 29 dicembre 2026

**I due modelli ad alberi di F02 si riproducono esattamente.** Nelle 6.386 revisioni dei 93 universi, le 12.772 stime ricalcolate da zero riproducono tutti i 3.506.624 punteggi depositati alla sedicesima iterazione, le 38.316 coppie delle tre specifiche e le 51.088 perdite di addestramento archiviate. Scarto massimo assoluto zero. Il distacco minimo fra la fine dell’ultimo esito utilizzato e la decisione è stato di 17 sedute.

| Area con 30 metà | Revisioni | Stime L e LA | Punteggi individuali | Confronti per ruolo con almeno 12 date | Massimi pari sullo storico originale |
|---|---:|---:|---:|---:|---:|
| TR | 2.139 | 4.278 | 3.019.584 | 15.360 | 0 |
| USA | 2.139 | 4.278 | 167.808 | 15.624 | 116 |
| EU | 2.108 | 4.216 | 319.232 | 15.159 | 0 |

**Il problema interessa lo spareggio USA a valle.** I 116 casi coincidono con l’elenco dell’audit originario. F02 ha dato la precedenza a un altro metodo 35 volte a parità con Ridge. In 32 cambia il nome indicato in quel voto. Correggendo soltanto queste priorità e propagando le scelte nella sequenza, cambiano 79 coppie di voto in 65 revisioni su 18 universi USA. La variazione si estende alle decisioni future del selettore che condiziona il secondo ETF al primo.

| Regola di parità | Combinazioni universo e ramo con proposte cambiate | Conti con ordini diversi a gestione fissa | Conti con ordini diversi dopo riesame | Scarto CAGR dopo riesame, punti percentuali |
|---|---:|---:|---:|---:|
| Solo precedenza Ridge | 32 | 28 | 26 | da −2,755 a +2,745 |
| Ordine stabile R, RA, L, LA | 40 | 35 | 33 | da −2,755 a +2,745 |

Per la sola priorità Ridge, dopo il riesame 10 percorsi scendono e 16 salgono, 6 rimangono invariati. Estendendo l’ordine stabile a tutte le parità, i nomi direttamente diversi diventano 43 e le coppie propagate 95 su 77 revisioni, in 21 universi. Le due righe si sovrappongono. La seconda è una sensibilità alla regola da usare quando Ridge è fuori dal gruppo di testa. I massimi e i minimi si riferiscono a singoli rami dei sottopanieri.

**Sul catalogo USA intero** il 2 aprile 2025 si modifica un solo voto di SECONDO. Sul conto il segnale di modalità cambia per una seduta, con identici ordini e saldi sia a gestione fissa che dopo riesame. Sui cataloghi TR ed EU la correzione non cambia le proposte. Per la sensibilità a ordine stabile, tutti i 41.694 ordini dei 40 controlli originali per due gestioni coincidono con F02. La correzione è rilevante per la riproducibilità delle varianti adattive nei sottopanieri. BP resta estraneo allo spareggio.

## Come interpretare la prova

La verifica riguarda i modelli L (nove indicatori) e LA (gli stessi nove e nove formule Alpha158). È una replica sugli stessi dati storici. Restano congelati i tre cataloghi, le 90 metà W17 e le scelte del piano F02. Le maschere sono ricostruzioni retrospettive. Una coincidenza numerica con i risultati depositati non prova la disponibilità in tempo reale dei dati.

### Stima

Per rendere il controllo indipendente dal codice originario di preparazione, `alberi.py` costruisce il campione direttamente dalle chiusure rettificate F29. Usa Python 3.12.16, NumPy 2.3.5 e l’API nativa di LightGBM 4.6.0. Si evita la dipendenza dal gestore di dati e dal registro di esperimenti di Qlib. La verifica riguarda lo stimatore, senza ricostituire l’intero ambiente Qlib. Il programma controlla SHA-256 del pacchetto F02, dei pannelli, dei punteggi e dei segnali. Il pannello ordinato, i calendari e le maschere determinano la corrispondenza delle colonne.

- Decisione alla seconda seduta mensile. Le 127 chiusure terminano alla seduta precedente. Le osservazioni meno frequenti sono proiettate sui ranghi del gruppo denso, con il fattore di qualità W28.
- Alla data della previsione entrano soltanto sezioni con esito a 21 sedute completato da almeno altre cinque, oltre dieci titoli validi e almeno dodici sezioni. Ogni data ha pari peso e all’interno di ogni data tutti gli strumenti hanno pari peso. Il numero di osservazioni e l’ultima data utile sono verificati contro F02 per ogni stima.
- Entrambe le varianti ripartono da zero, con cinque foglie, almeno 45 osservazioni per foglia, 31 intervalli di suddivisione, tasso 0,075, seme 20261228. Le tre coppie sono lette dopo 16, 24 e 8 iterazioni dello stesso addestramento. L'archivio F02 conserva i punteggi individuali solo alla sedicesima iterazione. Alle altre due si verifica la coppia ordinata di testa. Le perdite di addestramento sono confrontate alle iterazioni 1, 8, 16, 24.
- Le misure di perdita riguardano il campione di stima. Il risultato economico prospettico e la superiorità di un modello richiedono altre prove.

### Parità e propagazione

`spareggi.py` ricostruisce le proposte dei quattro modelli in ogni posto di voto, lasciando trascorrere 21+5 sedute. Mantiene le ultime 36 revisioni mature, usa un mese solo se i quattro candidati sono tutti valutabili nel confronto e richiede almeno 12 mesi validi. Per ogni mese si esprime il doppio rango medio come intero e lo si divide per il numero dei titoli valutabili aumentato di uno. La somma a denominatore comune, calcolata in interi arbitrariamente grandi, rende esatti i confronti anche quando la copertura varia. A parità prevale il primo modello nell’ordine R, RA, L, LA. L’ordine residuo dopo R mantiene l’ordine delle colonne F02. Per isolare la sola precedenza richiesta per Ridge, una verifica separata modifica soltanto i casi in cui R appartiene ai massimi esatti, riproducendo altrimenti il criterio numerico di origine. Questa seconda ricostruzione verifica anche tutti i selettori originari in virgola mobile.

La prima elaborazione confronta il metodo archiviato con lo spareggio esatto lungo lo stesso storico. La seconda ricostruisce l’intera sequenza, incluso il secondo nome condizionato al primo corretto e i successivi dati disponibili per quel confronto. Un voto, una coppia proposta, una posizione in portafoglio e un ordine sono unità diverse. Il riferimento BP non usa questi tre selettori.

`effetto_voto.py` rielabora solo i rami in cui cambia almeno una coppia proposta. Mantiene le componenti storiche, ricalcola voto, pesi, banda e segnali di gestione. Verifica l’identità dei segnali originari, di tutti i saldi e di tutti gli ordini dei rami confrontati prima di misurare gli scarti. Usa i conti centrali F02 a coppia intera C con gestione fissa F e riesame R delle sedici combinazioni sulle finestre interne F02, con 25 mesi iniziali e ultimo mese interno escluso. Il riesame originale è controllato sui 16 percorsi archiviati, quello con parità esatta rigenera i 16 percorsi. Nessuna estensione ai percorsi K, G, T, ai test di costo o al mancato riuso degli incassi. L’esecuzione originale F02 include il limite sui volumi consuntivi e le disponibilità derivanti dalle vendite della stessa apertura. Il confronto quantifica le conseguenze dello spareggio nel simulatore storico.

## Riproduzione

Preparare i pannelli F29 e l'archivio F02 con le impronte indicate nel codice. Per la parte sul conto preparare anche la radice della replica del riesame con D2, W10, W19, W20, W23, W28, W29, W31, rebuild/senza, conto_TR e la copia originale di `attribuzione/attribuzione.py` da Perseo_Verifiche.zip posta alla radice con nome `attribuzione.py`. I sorgenti utilizzati sono elencati con SHA-256 in `sorgenti.sha256`. Sono necessari anche g++ e pandas 2.2.3. Usare sorgenti fidati. In una directory di lavoro nuova, con due cartelle di uscita vuote e distinte e percorsi assoluti nelle variabili e senza disabilitare le asserzioni di Python, eseguire dalla cartella degli script

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 alberi.py "$F02_ZIP" "$PANNELLI_F29" "$USCITA"
python3 spareggi.py "$F02_ZIP" "$PANNELLI_F29" "$USCITA"
python3 effetto_voto.py "$F02_ZIP" "$PANNELLI_F29" "$USCITA" "$RADICE_RIESAME"
python3 riepilogo.py "$USCITA"
python3 spareggi.py "$F02_ZIP" "$PANNELLI_F29" "$SOLO_R" --solo-r
python3 effetto_voto.py "$F02_ZIP" "$PANNELLI_F29" "$SOLO_R" "$RADICE_RIESAME"
python3 confronta.py "$USCITA" "$SOLO_R"
```

I file intermedi `corrette_*.npy` ricostruiscono scelte individuali e restano privati. Gli aggregati per universo sono in `alberi.csv` e `spareggi.csv`. Il file `aree.csv` distingue cataloghi completi e insieme delle 30 metà per area. I casi a pari merito lungo lo storico originario sono in `massimi.csv`, le differenze nella sequenza corretta in `effetti.csv` e il confronto dei conti interessati in `conto.csv`. Le 30 metà per area sono dipendenti. I file della sola precedenza a Ridge vengono prodotti nella seconda cartella e sono riportati qui con il prefisso `solo_R_`. Il file `confronto.csv` riassume entrambe le analisi.
