# Riscontro indipendente dei conti F08

Il controllo usa NumPy e la libreria standard di Python. Riprende la contabilità per eventi di F07 e la estende all'universo di F08. Non importa il simulatore. L'oggetto della verifica è il passaggio dai piani consegnati all'esecuzione simulata, con ricostruzione dei saldi dai movimenti. La stima del modello e l'origine delle variabili restano fuori da questo controllo.

## Riproduzione

Usare Python 3.12 con le asserzioni attive. Il primo percorso indica la replica di F06, con piani e risultati EJ in `run/` e distanze per gruppo in `work/`. Il secondo contiene le matrici di mercato, i piani, i saldi giornalieri, le operazioni simulate e le statistiche finali di F08. Il terzo è la destinazione dei prospetti aggregati. Per una verifica parziale si può specificare una sola area.

```sh
python verifica.py RADICE_F06 sim8 CARTELLA_CSV TR USA EU
```

Per ogni area il programma rigenera il calendario di 82 mesi dalle sedute. Nella matrice completa controlla sulle colonne già presenti in F06 i prezzi, la disponibilità, le conferme, i volumi, le mediane di volume e le distribuzioni. Per gli strumenti aggiunti usa le serie complete ricevute. Il campo `ordini_fuori_pannello_F06` conta gli eseguiti sui nuovi strumenti rispetto alla matrice ridotta. Non equivale al numero di strumenti aggiunti.

## Dal piano ai movimenti

- H deve coincidere con il piano F06 e con tutti i saldi e gli ordini archiviati per EJ. Per ciascuna alternativa i movimenti precedenti alla prima divergenza eseguibile e i saldi fino alla sua apertura inclusa devono coincidere con H. Il campo `saldi_comuni_H` misura questo tratto obbligatorio, incluso il confronto integrale di H.
- Il programma controlla i pesi di piano e la validità dei nomi. Nelle sostituzioni verifica che rimangano i pesi di H, con al più un cambio e soltanto nella posizione minore tra due positive, la seconda a parità. Nelle varianti a coppia intera controlla l'obiettivo 50/50 quando il piano si discosta da H.
- Ogni acquisto deve risultare compatibile con il piano ritardato e con il limite di spesa al 95% della ricchezza disponibile di vigilia, ripartita secondo il peso autorizzato e il tetto di H. Sono controllati quote intere, limite di prezzo del 102% della chiusura precedente, commissioni e capienza giornaliera per strumento, sommando ordini ordinari e stop. Il confronto della cassa prima delle vendite con le prenotazioni al prezzo limite riguarda le quantità eseguite. Le richieste poi ineseguite rimangono controllate dal simulatore.
- Per gli stop verifica riferimento d'ingresso, soglia per gruppo, eseguibilità e penalità di prezzo. Controlla data, quantità e prezzo delle uscite urgenti alla prima seduta con capienza, inclusi i residui dopo un parziale. Per gli acquisti anticipati rispetto alla scadenza del blocco successivo a uno stop eseguito o a un avviso J richiede una conferma disponibile prima del piano. Le colonne delle conferme contano questi rientri e aumenti.

## Dai movimenti ai saldi

Il programma calcola le quote dopo ogni eseguito e le attribuisce alle aperture successive fino alla variazione seguente. Impone quote e cassa non negative. Il saldo giornaliero è composto dal valore delle posizioni all'apertura prima delle operazioni, dalla cassa e dalle distribuzioni maturate, escluse dalla disponibilità per gli acquisti. L'ultima apertura serve soltanto a valorizzare il conto. Lo scarto assoluto ammesso sul saldo è inferiore a 0,0000001 unità monetarie. Si verificano anche le metriche e i sottoperiodi pubblicati.

I prospetti di ciascuna area aggregano le 11 regole per composizione, periodo e scenario. I risultati comprendono le metà sovrapposte, le diverse ipotesi di esecuzione e la ripartenza da 10.000 a gennaio 2024. Queste serie condividono le stesse osservazioni di mercato. I conteggi misurano il volume dei controlli eseguiti. Le simulazioni non certificano la negoziabilità storica ai prezzi registrati.
