# ALFY-01B · Piano di ricostruzione e condizioni di arresto

29 dicembre 2026 · Chat ETF «Ok procedi con ALFY-01B su tutti e 4 i punti». Base f078b7a44738b983d34b9976098030181ced652d, [audit di partenza](../README.md). Il mandato autorizza ALFY-02 solo dopo quattro verifiche positive in ciascuno dei tre universi. Nessun aggiornamento operativo.

## 1. Le rettifiche pregresse dipendono dal futuro?

Ricostruire gli input da fonti anteriori alla bonifica EQ17 o dai file del fornitore senza importare le scelte ex post. Mantenere separati prezzo di un fatto e disponibilità della sua versione. Le barre assenti rimangono assenti. L'esclusione selettiva a posteriori delle sole anomalie è un controllo di sensibilità, mai il filtro causale. Contare per mercato il riuso delle vecchie rettifiche, i dati nuovi o discordanti e la sensibilità del filtro di liquidità. Verificare che né il troncamento né perturbazioni del futuro cambino segnali o ammissibilità nel passato. Nessun dato congelato a posteriori sarà dichiarato disponibile alla data della barra senza evidenza.

## 2. Sono ricostruibili quotazioni, eventi e calendari?

Periodo di misura 2 gennaio 2020–2 novembre 2026, inizializzazione eventualmente dal 2019. Ricostruire in Parquet i prezzi osservabili nelle fonti, privilegiare OHLC non total return, eventi distinti e data locale di borsa. Controllare calendario per sede, valute, duplicati, prezzo e volume, eventi, frazionamenti già incorporati dal fornitore, buchi, salti e coerenza dei rendimenti. Non confondere OHLC rettificati per split con nominali. Vietato inventare data di pubblicazione, data di ammissione, revoca o esecuzione. Identificare i casi non risolti. La perdita del listino non equivale a prova di delisting.

## 3. Quali strumenti esistevano ed erano negoziabili?

Cercare fonti storiche per inclusioni, leva, uscite e disponibilità TR. Incrociare identificativi permanenti, mercato e data con archivi aggiuntivi e fonti esterne, verificando copertura delle cessazioni. Non estendere all'indietro snapshot, primi prezzi o liste odierne. Separare negoziabilità Xetra da TR. Raccogliere anche riscontri parziali documentabili.

## 4. Quanto si può ampliare e quanto resta dopo i filtri?

USA ed EU estesi a tutte le serie coerenti recuperabili. Separare inventario, identificativi unici, barre, filtro di liquidità e universo effettivamente certificato. TR/EU EUR e USA USD. ADV21 fisso ≥ 1.000.000, 21 sedute incluse t, nessun riempimento, distinguere volume nullo osservato da seduta mancante. Filtro cloni a correlazione strettamente > 0,98 nelle ultime 63 sedute, riferimento di prontezza a 252 rendimenti. Nessuna selezione in base a esiti futuri. Stime su snapshot unicamente diagnostiche. Non ampliare con ETC, titoli azionari o quotazioni duplicate.

## Decisione

PASS globale solo con superamento di tutti i controlli in TR, USA ed EU e un universo utilizzabile in ciascuno, con prove di disponibilità storica, prezzi, eventi, causalità, ammissioni, esclusioni e cessazioni. In assenza di prova classificare il controllo come incompleto o fallito e fermare ALFY-02. Verifica delle impronte di ALFY-00 prima delle analisi e nuovi test sui moduli aggiunti. Se ammesso, ALFY-02 conserva il protocollo approvato (benchmark momentum, modelli regolarizzati fissi, osservazioni disgiunte, purging ed embargo ≥ H, soglia t > 2 e IC superiore al momentum). Nessun ordine reale.
