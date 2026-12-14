# ET19-B · Ortogonalità nel tempo

Aggiunta dopo il controllo a rumore bianco e prima delle metriche sui rendimenti futuri ET19. In presenza di rumore puro il bilancio e |e| costruito da una stima mobile e la velocità hanno una forte relazione armonica anche quando la proiezione contemporanea è ortogonale. L'ortogonalità nello spazio della finestra non garantisce ortogonalità fra finestre sovrapposte.

## Controllo analitico

In una finestra di n rendimenti, assumere per il controllo una costante più rumore gaussiano indipendente a varianza comune. Detrarre solo la media per il calcolo della norma S. Porre d = n−1. L'errore e è la proiezione su una direzione di norma 1 ortogonale alla costante. Correggere il canale firmato con la funzione
R* = e |e| − d Γ(d/2) S e / [√π Γ((d+3)/2)].
S è la norma, non la deviazione standard. Sotto il riferimento sferico l'attesa del prodotto con ogni componente lineare è nulla, anche per finestre disallineate sotto indipendenza degli incrementi esterni. Il rapporto tra momenti è fissato dall'integrale sulla sfera. Non si stima dai rendimenti successivi. La trasformazione può invertire il segno delle piccole sorprese. R* non conserva l'interpretazione di predominanza positiva o negativa di R.

## Prove

Verificare il risultato su 12.000 percorsi indipendenti di rumore gaussiano e su casi di stress con innovazioni t a 5 gradi di libertà e grande impulso finale. Misurare il prodotto incrociato normalizzato delle quadrature e la concordanza di fase delle singole finestre, che non sono equivalenti. Testare sui medesimi dati e finestre reali la concordanza, rotazione e correzioni di ET19 con R*, senza modificare la famiglia iniziale. Ripetere i controlli sulla fase pura, componente tangenziale e affidabilità. Nessun criterio adattato agli esiti di mercato.
