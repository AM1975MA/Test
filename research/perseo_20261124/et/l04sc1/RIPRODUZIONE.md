# L04SC1 · Replica

Scompattare il pacchetto in una nuova directory. Dalla directory madre di sc eseguire i comandi seguenti con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, Linux. Le impronte possono variare con le librerie, l’hardware e la compressione. In caso di differenze verificare prima le chiavi e poi i singoli punteggi.

## Controllo rapido

Il pacchetto privato contiene segnali, esiti, famiglie, gruppi e tabelle. Eseguire dalla directory madre di sc.

```bash
sha256sum -c sc/locked.sha256
python sc/check.py
python sc/extra.py
python sc/coverage.py
```

## Replica integrale

Copiare i quattro archivi originali indicati in sc/input.sha256 dalla cartella privata ETF in data/ETF. Il comando seguente controlla gli archivi, ripete addestramento e validazione, verifica le impronte e lancia i riscontri indipendenti. Non occorre riscaricare le quotazioni. I precedenti S, R, Conf e le rose sono input congelati, senza ricostruire qui il lavoro precedente a L04SC1. Eseguire in una copia, poiché i risultati vengono rigenerati.

```bash
bash sc/replica.sh
```

## Come leggere le prove

- PIANO, BLOCCO e locked precedono la valutazione primaria. PIANO_B e PIANO_C sono supplementi esplorativi definiti dopo aver visto i risultati delle fasi precedenti. FONTI documenta la ricerca SciSpace.
- forecast usa i primi accessi ET165 da j=3 a j=57. Ogni data usa ranghi fra idonei dello stesso mercato. Le cinque logistiche usano 5 variabili ciascuna. La logistica congiunta e gli alberi usano tutte e 25. Imputazione per mediana della data. Un mese di training senza entrambi i segni estremi viene escluso. Il segno è positivo per punteggio maggiore o uguale a zero. I punteggi non sono probabilità calibrate. time registra i 102 tagli e le righe imputate per singola cella.
- privsc/TR.npz, EU e USA contengono scores, labels e keys nell’ordine di priv2. Le chiavi sono indice ETF e numero del rinnovo da zero. Per il codice usare names e per la data dates di priv2. X e fields contengono famiglia e valori di riferimento. bits usa la posizione in groups come numero di bit, riga 90 per il catalogo. I 90 panieri hanno identificativi 71–100, 171–200 e 271–300. priv3/y contiene il rendimento semplice verificato. I dati granulari rimangono nel pacchetto privato.
- summary contiene statistiche per modello e rosa. up e down sono richiami ponderati. raw è la quota di righe corrette. BA è la media dei due richiami, AUC la capacità di ordinare rialzi sopra ribassi all’interno di ogni data con entrambi i segni. exact conta le inversioni vere per cui entrambi i segni sono giusti. annual separa gli anni, monthly conserva numeratori e denominatori per data. bands, criteria e baskets riportano intervalli, criteri e confronti fra panieri. abstain confronta ogni nuovo modello con S sugli stessi casi.
- extra misura la riallocazione di un numero fisso di pronostici rialzisti. select isola frazioni di S. cover confronta le combinazioni per rosa e per livello di copertura. OR indica O forte e R altrimenti, OS indica O forte e S altrimenti. Le soglie sono interne a ogni rosa e mese. Le colonne dR, dO e dS sono differenze di BA in punti. I file privsc/*baskets.csv contengono i dettagli. all_signs estende il controllo ai rendimenti non nulli e ai piccoli movimenti per la diagnosi finale. catalog_calls contiene l’indice di riga, l’indicatore della metà superiore di O, il segno positivo di OR e quello di OS.
- Il protocollo non conta il numero di panieri come repliche temporali. Le stime rimangono di sviluppo. I file audit descrivono il perimetro dei riscontri. Non sono stati verificati ordini o rendimento del conto.
