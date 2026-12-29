# F10 · Riconciliazione dei piani trasmessi e dei conti

La verifica ricostruisce i saldi a partire dagli eseguiti e dai prezzi. Usa Python 3.12, NumPy e le asserzioni attive. Il codice di partenza è il verificatore per eventi di F09. La procedura non importa il simulatore.

## Riproduzione

```bash
python3 -B f10/verifica_conto/verifica.py orig sim8 sim10 tmpver10 TR USA EU
```

Adeguare il percorso del verificatore all'eventuale nome della cartella estratta. Gli argomenti indicano la replica di F06, il pannello completo di F08, i risultati privati di F10, la destinazione dei prospetti aggregati e le aree da verificare. Si può indicare una sola area. Con tutte e tre le aree si ottiene anche `totali.csv`.

- F06 fornisce i piani H, gli eseguiti e i saldi di EJ in `run/`, le distanze di stop in `work/`.
- Per F08 si verifica la corrispondenza del calendario e delle colonne di mercato disponibili anche in F06. I campi controllati comprendono aperture, minimi, osservabilità, prezzi di vigilia, volumi, mediane, distribuzioni, conferme e variazioni in apertura.
- Da F10 si leggono i segnali settimanali, le scelte mensili registrate in due formati, gli obiettivi giornalieri, i saldi, i movimenti e il riepilogo di ciascun conto. I prospetti per area aggregano le nove regole J, G, D, R, E, F, N, K e V nelle diverse composizioni e ipotesi di esecuzione. I cataloghi includono anche la ripartenza di gennaio 2024.

## Piano e calendario

Le settimane iniziano nella prima seduta disponibile dal lunedì alla domenica. Gli aggiornamenti richiedono 63 intervalli completi prima della data del piano. Si verificano le date, il numero di osservazioni mature e la distanza temporale dall'ultimo risultato disponibile. Il primo segnale richiede almeno 26 esempi dopo l'orizzonte di misura e le cinque sedute aggiuntive.

Gli obiettivi attivi devono rispettare i pesi di H. Il primo nome con peso positivo resta quello del piano originale se presente nella prima colonna. Il secondo può differire solo quando entrambi sono investiti e il secondo ha peso minore o uguale. Le alternative J, G, D, R ed E devono usare gli stessi nomi a parità di data.

Il verificatore legge il livello mensile di J e ricostruisce i rientri giornalieri G, D ed E dai segnali emessi. Ricava la sola quota iniziale di Z compatibile con le istruzioni R e J e verifica gli scatti di R. Controlla che l'incremento di J sia compatibile con le condizioni di mercato registrate e con l'assenza di riserva di cassa. I contatori `passi` riguardano il trasferimento di 25 punti percentuali di obiettivo, indipendentemente da quante quote siano state acquistate. Sono considerate anche le coincidenze fra inizio mese e inizio settimana.

Per F, N, K e V il candidato selezionato deve essere lo stesso nell'archivio e nel prospetto delle decisioni, risultare ammesso e coincidere con l'intera sequenza di obiettivi di ciascun mese. Prima della maturazione di dodici mesi si richiede la compatibilità con Z. Le colonne `mesi_univoci` contano i mesi che ammettono una sola alternativa dati i vincoli. Più regole possono produrre lo stesso piano. La verifica riguarda la trasmissione delle istruzioni e presuppone che i segnali settimanali e la scelta economica siano verificati separatamente.

## Movimenti e cassa

I movimenti devono coincidere con il conto EJ fino alla prima seduta che possa risentire di un piano diverso. I saldi coincidono fino all'apertura di quella seduta inclusa. Si controllano anche i prefissi comuni fra G e J, D e G, E e G, R e G, e fra ciascuno dei confronti N, K, V e il principale F. Nel caso di obiettivi identici, il confronto riguarda l'intero conto.

Per ogni operazione si verificano l'ordine temporale, i prezzi, le commissioni, le quantità intere, la copertura delle vendite, i limiti di volume e il collegamento al piano trasmesso con il ritardo previsto. Si sommano il peso della parte attiva e l'eventuale componente passiva sullo stesso nome. Le quote dopo l'acquisto, valutate ai prezzi di vigilia, non devono superare il 95% della ricchezza spendibile moltiplicata per il peso autorizzato. Il limite considera anche il tetto di H e lo shock della seduta. Gli acquisti eseguiti devono risultare coperti prima di utilizzare i ricavi delle vendite del giorno, anche valorizzando gli acquisti al 102% della chiusura precedente e includendo le commissioni.

Si verificano le soglie di stop, la protezione del riferimento esclusivamente passivo, le uscite urgenti alla prima capienza utile e le conferme necessarie per i rientri anticipati dopo stop eseguito e per gli aumenti successivi a un avviso della protezione J. Quest'ultima è una regola di esecuzione già in vigore, distinta dalla nuova strategia J.

Il saldo a ogni apertura deriva dagli strumenti in portafoglio, dalla cassa e dalle distribuzioni accantonate e non spendibili. L'ultima apertura è di sola valutazione. Lo scarto ammesso nella ricostruzione è inferiore a 0,0000001 unità monetarie. Si confrontano anche le metriche di riepilogo e dei sottoperiodi.

## Limiti

Il controllo non ricostruisce le richieste prive di eseguito, le ulteriori riduzioni temporanee del piano attivo o i prezzi aggiunti dopo F06. Non certifica la liquidità storica, il book o gli eseguiti reali. Composizioni, ritardi e ripartenze condividono osservazioni. I conteggi misurano il volume dei riscontri tecnici.
