# F16 · Verifica indipendente delle stime e delle selezioni

La replica legge i saldi H, Z, h e quelli delle otto nuove varianti interne. Assume come dati congelati le variabili settimanali e le due previsioni di ripartenza di F15. Non importa codice della simulazione e non verifica i movimenti del conto.

1. Ricostruisce le prime sedute settimanali. Una coda rilascia gli esiti solo dal giorno h+27. Il calo massimo dalla base fissa h+1 si misura sulle aperture da h+2 a h+22. La probabilità usa tutte le osservazioni, la gravità solo i casi con perdita almeno pari al 3%. Si verificano numerosità mature, quattro stime per ciascun obiettivo, medie storiche, selezioni sulle ultime 52 osservazioni valutabili e piani giornalieri r, v, x.
2. Ricostruisce i mesi dal calendario. Una seconda coda accoglie i rendimenti delle varianti soltanto dopo cinque sedute dall’apertura di chiusura del mese. Lo scarto è la variazione del vantaggio logaritmico su Z da una a due sedute. La verifica comprende le medie crescenti e recenti, la scelta sulle ultime 24 previsioni mature, i pesi di utilità, le penalità, i veti sul prodotto dei fattori e le decisioni N, L, C, P. Gli ultimi esiti non ancora maturi si calcolano soltanto alla fine per riconciliare il consuntivo.
3. Scelte e numerosità devono coincidere esattamente. Le stime e i punteggi ammettono uno scarto assoluto di 2 × 10⁻¹². Il file `verifica.csv` viene scritto solo al completamento di tutte le 93 serie. Le scelte includono i ripieghi iniziali su Z. Il numero di stime del ritardo esclude la colonna di Z, sempre nulla quando disponibile.

## Interpretazione

L’orizzonte di rischio di Z parte sempre da h+1. L’apprendimento mensile del ritardo misura lo scarto realizzato sui conti interni continui, che comprende anche effetti persistenti di allocazioni passate. Non isola il solo prezzo di esecuzione. Il veto riguarda i mesi forti già conclusi, senza garantire il prossimo rialzo. La verifica cronologica non certifica la disponibilità passata degli input, la fattibilità degli scambi o l’indipendenza statistica delle settimane, dei panieri e delle prove di ricerca.

## Esecuzione

Eseguire con Python e NumPy, asserzioni attive e la cartella sim15b accanto a sim15. DEST indica la cartella del rapporto.

```bash
OPENBLAS_NUM_THREADS=1 python3 -B f16/revisione/verifica.py sim3 sim13r sim15 sim16 "$DEST"
```
