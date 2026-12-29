# Verifica dei piani e dei conti di F09

La procedura legge i piani e gli eseguiti archiviati, senza richiamare il simulatore. Usa Python 3.12 con NumPy e le asserzioni attive. I passaggi contabili derivano dalle verifiche F08 e F08B. Il controllo riguarda le nove nuove regole B, HB, HM, HU, P, Q, Z, Y e X.

## Riproduzione

```sh
python3 -B f09/verifica_conto/verifica.py orig sim8 sim9 tmpver9 TR USA EU
```

Sostituire il percorso dello script se la cartella è stata rinominata. Gli argomenti indicano nell'ordine la replica F06, le serie archiviate F08, l'esperimento F09, la cartella per i prospetti aggregati e le aree da verificare. Una sola area permette un controllo parziale. Con tutte e tre le aree viene scritto anche `totali.csv`.

- La replica F06 contiene in `run/` i piani H, gli eseguiti e i saldi EJ e in `work/` le distanze di stop.
- F08 fornisce il calendario, il pannello completo e le date degli aggiornamenti. Il controllo riscontra sulle colonne già presenti nel pannello F06 la corrispondenza di aperture, prezzi di vigilia, minimi, osservabilità, volumi, mediane, distribuzioni, conferme e variazioni in apertura.
- F09 fornisce coppie e punteggi emessi, scelte mensili in CSV e nell'archivio dei pesi, piani giornalieri, saldi, movimenti e statistiche di ciascun conto.

## Verifiche sui piani

Le date di aggiornamento devono corrispondere a quelle di F08 ed essere seconde sedute mensili. Fino alla prima data disponibile B, HB, HM e HU devono conservare H. Successivamente B deve riportare la coppia emessa con pesi uguali. Per HB, HM e HU la verifica ricava dai punteggi registrati se il primo nome del modello può entrare al posto del secondo di H. Il primo di H rimane invariato anche quando ha il peso minore. L'intervento è ammesso solo con due pesi positivi e secondo peso minore o uguale, un nome distinto e un vantaggio di punteggio osservabile.

Il segnale L viene ricalcolato con 63 intervalli fra aperture, incluse le distribuzioni successive alla prima apertura e fino all'ultima. Lo stallo è ricavato dalla serie H centrale fino alla vigilia di inizio mese. Il controllo verifica la corrispondenza giornaliera di P con H o HB e di Q con L o con la riduzione per stallo e mercato non positivo.

Ogni mese di Z e Y deve riprodurre per intero la scelta registrata fra H, L, P e Q, coerente in entrambi gli archivi. Per X è escluso P. Prima dei dodici esiti maturi si richiede L. Quando più alternative producono gli stessi obiettivi non si può dedurre quale sia stata scelta dai soli piani. Le colonne `mesi_univoci` contano i mesi che permettono di distinguerla. Le sostituzioni sono espresse in giornate di piano, a prescindere dall'esecuzione.

## Verifiche sugli eseguiti e sui saldi

Per ogni conto si controllano la data della prima possibile divergenza da H, l'uguaglianza dei movimenti precedenti e dei saldi fino all'apertura di quella data inclusa. Si verificano la compatibilità degli acquisti con il piano ritardato e il tetto al 95% della ricchezza disponibile ai prezzi di vigilia. Il peso consentito somma l'eventuale quota passiva dello stesso nome e la quota attiva soggetta ai limiti di H e alla riduzione per shock del giorno. Il limite superiore non riproduce le ulteriori riduzioni temporanee del piano attivo. Gli acquisti eseguiti devono essere coperti al prezzo limite del 102% della chiusura precedente, commissioni incluse, senza usare i proventi delle vendite della stessa giornata.

Per ciascuno strumento e seduta si verificano quantità intere, assenza di vendite allo scoperto, vincoli sul volume effettivo e sulla mediana, commissioni, prezzi, soglie di stop, protezione del riferimento esclusivamente passivo e prima seduta con capienza per le uscite urgenti. I rientri prima della scadenza dopo stop eseguito e gli aumenti anticipati dopo avviso J richiedono una conferma disponibile prima del piano.

La ricostruzione delle quote segue ogni movimento. Il saldo giornaliero è la somma del controvalore prima delle operazioni all'apertura, della cassa e delle distribuzioni accantonate, escluse dalla disponibilità per acquistare. Cassa e quantità non possono diventare negative. L'ultima apertura è di sola valorizzazione. Lo scarto assoluto ammesso sui saldi è inferiore a 0,0000001 unità monetarie. Si confrontano anche le metriche e i sottoperiodi pubblicati.

## Limiti

La verifica prende i punteggi e le coppie già emessi come ingressi. Non ripete l'addestramento, la scelta economica fra i piani ammessi, le richieste rimaste senza eseguito o la ricostruzione dei prezzi esterni al pannello F06. Non certifica la negoziabilità storica. I prospetti per area aggregano le nove regole per gruppo e scenario, compresa la ripartenza di gennaio 2024 nei cataloghi. Metà, scenari e ripartenze condividono osservazioni. I conteggi misurano il volume dei controlli.
