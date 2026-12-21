# ET188 · Riproduzione e dizionario

L'archivio privato Perseo_ET188.zip contiene il rapporto, il codice, le tabelle e le matrici riservate. Le quotazioni e i piani sottostanti sono negli archivi precedenti. Per il controllo autonomo, estrarre in una directory nuova e avviare dalla radice.

```bash
bash et188/replica.sh
python -B et188/rapporto.py copia.html
cmp copia.html Perseo_ET188.html
```

Per ricalcolare i conti dall'origine usare **bash et188/replica.sh /percorso/archivi**. Servono Perseo_ET173.zip, Perseo_ET181.zip, Perseo_ET182.zip, Perseo_ET184.zip, Perseo_ET185.zip, Perseo_ET186.zip e Perseo_ET187.zip. Le impronte sono in [replica.sh](replica.sh). Si ricostruiscono i dati da ET182, poi si usano i segnali e i conti congelati dei cicli successivi. La procedura crea una directory separata e confronta le tabelle e, ove presenti, le matrici private byte per byte. Usare Linux con Bash, Python 3.12, numpy 2.3.5, pandas 2.2.3, zstandard 0.25, unzip, sha256sum e g++ con C++17. Pandoc serve per l'HTML. Variando librerie o compilatore verificare prima le differenze numeriche e poi quelle di compressione.

## Basi

F7 e UNICA sono controlli. E14, E0013 ed E0414 condividono la scelta dei nomi e differiscono per pesi. E0414+C ammette lo scambio dei due ruoli quando probabilità e beneficio concordano. A00 e A10 usano E0244 senza e con lo scambio F7, B10 usa E0444 con F7. S00 e S10 usano E0344 senza e con F7, S11 aggiunge concordanza. R2 riparte dai pesi F7 con concordanza, R3 a pesi uguali prima delle protezioni. DIN e DIRETTO hanno pesi dinamici ET185. I parametri sono esattamente quelli di et184/out/schema.json, et184/out/ricomposte.json e dei pesi congelati ET185.

## Modalità

- base lascia la strategia invariata. R dimezza il rischio e O sovrappesa un titolare. X combina R e O.
- P filtra R per persistenza. N filtra R per beneficio netto previsto positivo. RP richiede entrambe le condizioni. ON filtra O per beneficio positivo.
- C combina RP e O. CN combina RP e ON. R+ON, P+O, P+ON, N+O, N+ON completano la matrice. L'etichetta C come modalità è distinta dal suffisso +C nel nome di una base.
- O_7, P_7, PO_7 applicano il calendario di ET187 a O, P e P+O. O_nat, P_nat e PO_nat usano lo stesso calendario con avvisi ricalcolati. Per le prime 18 modalità il conto di riferimento per i segnali è DIN.
- Superata la soglia, il broker può ancora bloccare un'azione. In vincoli_TR la colonna altro comprende blocchi, esposizione non disponibile o periodo di attesa. Gli avvisi operativi includono anche i casi con esito a cinque sedute non valutabile. La precisione in qualita.csv usa soltanto gli esiti osservabili. Per questo i due conteggi possono differire.

## Tabelle e dati individuali

In out i file conto_AREA e tempo_AREA sono CSV gzip. Rendimenti, perdite e scarti in frazioni. La taglia 0 indica l'insieme dei panieri di verifica, 40, 60 e 80 le percentuali di catalogo, 100 il catalogo intero. I suffissi U e B si riferiscono a UNICA e alla propria strategia senza interventi. delta è differenza di mediane, app è mediana delle differenze individuali. dd90 è il 90° percentile tra i conti della perdita massima. maxEccessoDD è la mediana dei peggioramenti massimi individuali tra i quattro scenari. entroRischio e conAggiunta sono conteggi, non percentuali. schermoUno conta chi supera i filtri contro UNICA e F7. conAggiunta richiede anche il miglioramento sulla propria base per le sole varianti. I costi monetari dipendono anche dal capitale ereditato. Le finestre sono sovrapposte, le esclusioni di mesi mantengono le decisioni già calcolate.

In tmp188 il file conti per mercato contiene y con assi replica, strategia, modalità, scenario, metrica. Il catalogo è l'ultima replica. Indici da zero. Le colonne 0–8 contengono le misure sui 58 mesi di ET182, 9–16 CAGR, perdita, ordini, rotazione, costi, stop e perdite intermedie di ET185, 17–74 rendimenti logaritmici mensili e 75–80 i conteggi di ET187. azioni è indicizzata alla data del segnale anche se l'esecuzione ritarda. I file segnali contengono le previsioni, i due identificativi originari e i riscontri necessari per la valutazione.

Per gli ordini, ogni replica è un blocco con prefisso di lunghezza a 4 byte little endian e compressione zstd. Il blocco decompresso inizia con 16 × 4 × 21 interi uint16 in ordine strategia, scenario, modalità. Seguono le righe D8 di [conti.py](conti.py) in gruppi di queste lunghezze. Gli identificativi sono quelli degli indici ET185. In omissioni_TR.zst ogni blocco ha quattro uint16 (indice replica, strategia, data, scenario), 81 float64 e gli eseguiti. Per il dettaglio dei controlli consultare [verifica.py](verifica.py).
