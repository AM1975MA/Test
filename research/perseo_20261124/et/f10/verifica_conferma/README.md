# F10B · Riconciliazione dei rientri condizionati

Il verificatore ricostruisce il filtro sulle 126 sedute precedenti e controlla i conti di C e T. È autonomo e non importa il simulatore. Richiede Python 3.12, NumPy e le asserzioni attive.

## Riproduzione

Dalla cartella di lavoro, adeguando il percorso dello script al nome della cartella estratta, eseguire

```bash
python3 -B tmpver10b/verifica_b.py orig sim8 sim10b tmpver10b sim3 sim10 TR USA EU
```

Gli argomenti indicano nell'ordine la replica F06, il pannello F08, gli archivi privati dell'estensione, la destinazione dei prospetti, le serie interne H e I, i risultati F10 e le aree da verificare. I file `piani_b` riportano le verifiche di trasmissione per gruppo. I file `conti_b` aggregano le due regole a parità di area, gruppo, orizzonte e scenario. Con le tre aree si ottiene anche `totali_b.csv`.

## Ricostruzione delle istruzioni

Si controllano i calendari di mercato e le date dei segnali settimanali, il conteggio degli esempi maturi, la data dell'ultimo esempio disponibile e il requisito minimo di 26 osservazioni. I saldi interni di H devono coincidere con il conto EJ della replica F06 nello scenario c1.

Alla prima apertura di ciascuna settimana, di indice `j`, si leggono per H e I le 127 aperture già concluse da `j-127` a `j-1` incluse. Si confrontano i rapporti fra saldo finale e iniziale. Il segnale di F10 è utilizzabile soltanto se esiste l'intero intervallo e il rapporto di H supera quello di I.

All'inizio del mese si ripristina la quota passiva di J. A ciascun segnale utilizzabile, compreso quello che coincide con l'inizio del mese, C ne toglie fino a 25 punti percentuali e T la azzera. Si confrontano ogni giorno il piano così ricostruito e quello trasmesso, inclusi nomi e pesi attivi. Si controlla che la quota passiva resti almeno pari a quella di G per C e di D per T.

La colonna `superano_filtro` conta le settimane con il doppio requisito, anche quando il piano è già interamente attivo. I campi `mesi_C_attivi` e `passi_C` contano rispettivamente i mesi con riduzioni e il numero di passi da 25 punti. Le differenze fra piani si misurano nei mesi con almeno una seduta in cui gli obiettivi divergono. Le quote effettivamente acquistate dipendono anche dai vincoli del conto.

## Movimenti e saldi

Per ogni replica si controllano la coincidenza iniziale di ordini e saldi con EJ, il confronto di C con J e G e quello di T con J, D e C fino al primo cambiamento del piano, tenendo conto del ritardo di esecuzione. Si esaminano i tre cataloghi, le 90 metà e le ripartenze del 2024 dei soli cataloghi, nei quattro scenari di F10.

Si ripetono i controlli per eventi di F10 su quantità intere, copertura, costi, capienza, disponibilità di cassa prima delle vendite, tetti di peso, stop, uscite in attesa, condizioni di rientro e corrispondenza dei dati di mercato comuni a F06 e F08. Si ricostruiscono i saldi a ogni apertura da cassa, titoli e distribuzioni accantonate. È richiesto uno scarto assoluto inferiore a 0,0000001 unità monetarie. Si confrontano anche le metriche complessive e dei sottoperiodi.

## Limiti

La verifica assume i segnali settimanali e la quota iniziale di J di F10 come dati in ingresso. Non stima nuovamente il modello, non ricostruisce le richieste prive di eseguito o le ulteriori riduzioni temporanee del piano attivo e non certifica la liquidità reale. Le valutazioni condividono le stesse osservazioni e non costituiscono campioni indipendenti.
