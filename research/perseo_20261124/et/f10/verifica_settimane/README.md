# F10 · Verifica indipendente delle previsioni settimanali

**Su TR il segnale di ripartenza è molto meno preciso nei primi anni.** Fra le 156 settimane con previsione ed esito interamente osservabile entro l'apertura del 1° dicembre 2023, H sale e supera I a 5 e a 10 sedute in 30 casi. La regola si attiva 33 volte, con 5 conferme e 28 falsi segnali. Manca 25 delle 30 ripartenze. La precisione è 15,2%, contro una frequenza osservata del 19,2%. Dal 2024 le conferme salgono a 35 su 63 attivazioni, con precisione del 55,6% e frequenza del 39,6%.

| Catalogo TR | Settimane valutabili | Ripartenze | Segnali | Conferme tra i segnali | Brier locale meno storico |
|---|---:|---:|---:|---:|---:|
| Fino a novembre 2023 | 156 | 30 | 33 | 5 | +0,000444 |
| Fino a dicembre 2023 | 160 | 33 | 34 | 6 | +0,000293 |
| Dal 2024 | 144 | 57 | 63 | 35 | −0,008326 |
| Intero periodo | 308 | 92 | 98 | 42 | −0,003461 |

Il Brier misura l'errore quadratico medio delle probabilità di ripartenza. Un divario negativo favorisce la probabilità locale sulla frequenza storica crescente disponibile in ciascuna settimana. Le prime due righe si sovrappongono. Per le letture iniziali si richiede che anche la valutazione a 21 sedute sia conclusa entro la prima apertura del mese seguente. Dal 2024 si considerano decisioni da gennaio 2024 con esiti disponibili. Quattro settimane a cavallo del cambio d'anno rientrano solo nel conteggio complessivo.

Dei 56 falsi segnali TR, 12 corrispondono a rimbalzi iniziali senza conferma e 44 mancano già il primo rialzo relativo. Fra le settimane in cui il rialzo iniziale si è effettivamente verificato, il Brier della probabilità condizionata di conferma è 0,205475 contro 0,202994 per la frequenza storica condizionata. Il criterio settimanale dedicato ai rialzi eccezionali si attiva su TR 11 volte, di cui una soltanto in aggiunta al segnale ordinario. In quella settimana H non raggiunge il +10% a 21 sedute. Questi sono segnali teorici a prescindere dalla disponibilità di una quota di mercato da ridurre. Gli orizzonti economici sovrapposti e la condivisione dei titoli tra le metà impediscono di interpretare i conteggi come prove indipendenti.

## Riproduzione

Usare Python 3.12 con asserzioni attive, NumPy e pandas. Dalla radice che contiene i percorsi interni di F07 in sim3 e le previsioni di F10 in sim10, passare al verificatore la directory di destinazione e le aree da controllare. Adattare il percorso del programma alla posizione del fascicolo.

```bash
python3 -B f10/verifica_settimane/verifica.py sim3 sim10 tmpd10 TR USA EU
```

Il verificatore controlla le impronte delle serie F07 e ricostruisce le date con il calendario ISO di Python. Ricalcola gli otto indicatori troncando i saldi alla vigilia di ogni decisione. Una coda rilascia gli esiti solo al termine di 21 intervalli dall'apertura di esecuzione e di altre cinque sedute. La stima usa contatori per i 256 possibili stati e pesi interi da 1 a 256. Soglie e parità sono ricostruite per prodotto incrociato. Gli esiti usati per misurare gli errori sono letti dopo la ricostruzione delle previsioni. Il programma non importa il codice di stima di F10.

Su 93 composizioni si contano 31.899 date, 29.016 previsioni dal 9 novembre 2020 e 28.644 valutazioni con esiti completi. Le prime 31 settimane del calendario ammissibile di ciascun gruppo non hanno ancora 26 esempi maturi. Le ultime quattro previsioni non dispongono dell'esito completo. L'attesa minima fra apertura finale di un esempio e uso in stima è cinque sedute. I 279 tagli a 36, 48 e 72 mesi coincidono. Nessuna differenza di date, indicatori o decisioni. Scarto massimo sulle probabilità inferiore a 1,67 × 10⁻¹⁶.

I tre CSV includono le metriche per catalogo e per metà. Le lettere a, b, c identificano primo rialzo relativo, conferma a cinque e dieci sedute e rialzo di almeno il 10% a ventuno. Le colonne p usano le stime locali e quelle f la frequenza storica. I conteggi non certificano la ricostruzione dei saldi di ingresso, il voto mensile, i piani successivi, gli ordini o la loro eseguibilità.
