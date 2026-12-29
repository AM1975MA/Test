# F18 · Verifica della cronologia e delle decisioni

La verifica usa Python e NumPy senza importare il codice della strategia. Eseguire dalla directory degli archivi estratti con le asserzioni attive.

```bash
OPENBLAS_NUM_THREADS=1 python3 -B f18/revisione/verifica.py orig sim8 sim13r sim18 f18/revisione
```

Per ogni area si ricostruiscono i confini mensili dal calendario giornaliero e si riscontra la corrispondenza con F06. Per ogni composizione si controllano la soglia di liquidità di F14, l’esclusione dell’indice e l’unione disgiunta delle due metà di ogni coppia. Si ricalcolano gli esiti lordi dall’apertura successiva alla seconda seduta fino alla prima apertura del mese seguente, inclusi i dividendi registrati dopo l’entrata, preservando gli estremi mancanti.

La verifica usa i punteggi L e B emessi e ne ricava i capilista, la correlazione di rango, la qualità media dei primi due, lo storico utilizzabile e le scelte di memoria. Ogni esito accede alla selezione solo dopo cinque sedute dalla sua chiusura. Si verificano la numerosità del campione, la data più recente ammessa, i voti su un massimo di dodici sezioni complete, la soglia di sei osservazioni e l’andamento dell’indice a 63 sedute. Dai piani Z si ricreano i sei piani giornalieri, compresi i giorni di ritorno a Z. Si richiede uguaglianza esatta di scelte, piani e conteggi e tolleranza assoluta di 2 × 10⁻¹¹ sulle misure continue.

## Correzione del confronto con zero

Nella prima verifica due segnali USA risultavano positivi per effetto dell’arrotondamento numerico. La media del rango relativo dei primi due è una frazione con denominatore divisore di 2(n−1), dove n è il numero di esiti validi del mese. La ricostruzione razionale delle medie prossime a zero conferma sette parità esatte nelle metà USA, tre con correlazione media positiva. Due delle tre avevano prodotto fiducia per residui dell’ordine di 10⁻¹⁷. La correzione applica una tolleranza di 10⁻¹² alle due soglie di positività. Le stime USA sono state rigenerate prima dei conti definitivi.

## Ambito

Il CSV raccoglie i conteggi delle 93 composizioni. La colonna rendimenti comprende tutte le coppie ETF-mese in esame, inclusi dati mancanti e mesi di preparazione. Le righe di piano comprendono la data terminale. Le metà condividono date e strumenti tra coppie.

Sono assunti i dati di mercato, la composizione densa, le stime Ridge emesse e il piano Z. Restano esterni a questo controllo il ricalcolo dei coefficienti, la disponibilità storica sul broker e la simulazione delle esecuzioni. Il controllo della cronologia sullo storico non crea un campione indipendente per la stima dei rendimenti futuri.
