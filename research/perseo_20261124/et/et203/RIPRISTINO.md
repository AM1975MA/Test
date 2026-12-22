# ET203 · Ripristino e lettura

Il rapporto HTML è autonomo. Aprirlo con JavaScript per esplorare i 90 panieri, il catalogo e le omissioni mensili. Le tabelle fisse e il dettaglio delle sostituzioni sul catalogo TR restano consultabili anche senza eseguire script. I due conti L e P sono simulati.

## Replica completa

Copiare la cartella et203 in una cartella lab vuota. Collocare gli archivi privati nella cartella sorella input, rispettando percorsi e impronte di [FONTI.txt](FONTI.txt). ET202B è l’archivio precedente. Sono richiesti Linux, Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++, unzip e sha256sum. Da lab eseguire il comando seguente.

```bash
bash et203/replica.sh
```

Il primo stadio controlla le fonti, ripristina gli studi precedenti, ricostruisce liste, piani, stime, quotazioni nominali, eseguiti e metriche. Il secondo esegue le diagnosi e le verifiche indipendenti, controlla le impronte di 26 tabelle aggregate e otto CSV di dettaglio e confronta l’HTML. Usare una cartella pulita per ogni replica. Prima della replica è possibile controllare i file consegnati con sha256sum --quiet -c et203/SHA256SUMS dalla cartella di estrazione.

## Dati privati

Le matrici in tmp203 sono ordinate in blocchi A, B, C, D e Q. Ogni blocco contiene i 90 panieri e poi il catalogo. Unico modello di conto X, indice 0, piani con indice 4 e coppie N. Nei registri eventi_AREA j è l’indice di riga globale, in cambi.csv è l’indice entro il blocco, da 0 a 90. Gli indici numerici dei codici fanno riferimento a tickers nelle matrici lista_AREA. Le matrici di selezione e permesso per C e D lasciano disponibile l’universo di base. La scelta del successore usa lo stato di B nella funzione decide in coppie.py. Il numero di ETF in olc.npz comprende anche colonne ausiliarie e supera i 239 ISIN effettivamente assegnati a X nel periodo TR.

I file appaiati, parita_giorni e panieri_dettaglio mantengono le singole osservazioni. Gli eseguiti sono in L.npz, P.npz e D2_AREA.npz, con dimensioni dei registri in sizes e corrispondenze D2 in pointers. I dati sorgente, le previsioni e le posizioni restano nella Library privata. Il deposito GitHub contiene codice, tabelle aggregate, note di verifica e impronte.
