# F11 · Verifica indipendente delle scelte interne

Usare le asserzioni di Python 3.12 con NumPy, pandas e SciPy. Dalla radice del progetto dopo il calcolo dei percorsi, con il codice in `f11/verifica_memorie`, creare i prospetti con questi comandi.

```bash
python3 -B f11/verifica_memorie/verifica.py tmp8/data sim3 sim8 sim11 DEST TR USA EU
python3 -B f11/verifica_memorie/copertura.py sim11 DEST
python3 -B f11/verifica_memorie/soglia.py sim11 sim8 DEST
```

**Calendario ed esiti.** Il controllo non importa i moduli di stima. Ricostruisce le date dalle sedute effettive. Per i 18 candidati mensili usa i punteggi salvati e le chiusure per ricostruire i primi due nomi, la correlazione di rango e la posizione relativa. Verifica gli esiti delle tre varianti selezionate. Una coda ammette l'esito di un segnale a partire dalla ventiseiesima seduta successiva. Sono ricalcolati i pesi delle tre memorie, i dodici risultati comuni più recenti, le scelte e i due consensi. Non ristima i coefficienti Ridge e non valida la disponibilità degli strumenti presso il broker.

Le otto stime settimanali utilizzano i dodici indicatori ricostruiti con i dati fino alla vigilia e i soli esiti rilasciati dopo 22 più 5 sedute. Il controllo confronta le probabilità, i due segnali e le selezioni per errore quadratico medio in finestre di massimo 52 previsioni mature. Le righe di verifica riportano gli scarti numerici assoluti massimi. La colonna errori riguarda le discrepanze con gli archivi.

**Vincolo di copertura.** Anche il controllo M0 usa le date per cui la valutazione è completa su tutti i 18 candidati. Fra le 67 revisioni TR maturate in tempo per l'ultima scelta, 62 sarebbero disponibili per le tre sole memorie originarie e 50 sono comuni a tutti i candidati. La composizione della finestra di validazione differirebbe in 53 revisioni TR, 46 EU e zero USA nei cataloghi interi. Il confronto isola le scelte a calendario comune, senza simulare la rimozione integrale dei dati aggiuntivi.

**Soglia zero.** Le classifiche pari merito possono avere un rango medio esattamente nullo. Per quattro casi vicini alla soglia si verifica il segno con frazioni esatte e si replica il calcolo in virgola mobile. Tutti e quattro valgono esattamente zero. Due hanno un arrotondamento positivo che fa scattare il consenso, solo sui sottopanieri USA 09B e 14A. Le divergenze di soglia sono riportate a parte. Il numero di sostituzioni in `soglie.csv` è il conteggio di sedute con un secondo titolo diverso da quello di J. La verifica non ricalcola gli ordini e non misura il costo di quegli scambi.

**Esito delle 93 composizioni.** Le 6.386 revisioni mensili comprendono 5.659 scelte oltre la fase iniziale. Delle 31.899 date settimanali, 29.016 ammettono una previsione e 26.133 una scelta fra più stime. Gli intervalli minimi fra esito e impiego sono 17 sedute per la graduatoria e 5 per le settimane. Scarto massimo inferiore a 3,34 × 10⁻¹⁶ su pesi, voti e probabilità. Le scelte archiviate si riproducono tutte con la convenzione numerica originale.
