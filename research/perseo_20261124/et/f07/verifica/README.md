# Verifica indipendente delle simulazioni F07, F07B e F07C

Il programma controlla gli esiti con NumPy e la libreria standard di Python, senza importare il simulatore. I prospetti sono aggregati per area, gruppo e scenario. Ogni riga dei conti include tutte le 16 regole. Gli scenari e le metà condividono dati, il conto I è ripetuto e la ripartenza di gennaio 2024 è inclusa insieme ai conti lunghi. I conteggi misurano il lavoro di controllo. Le serie non sono osservazioni indipendenti.

## Come ripetere il controllo

Usare Python 3.12 con le asserzioni attive. Il primo percorso indica la radice della replica F06, con i piani e i risultati EJ in `run/` e le distanze di stop in `work/`. Il secondo indica la cartella `sim3/` con i risultati finali di F07 incluse le estensioni B e C, i saldi e i movimenti simulati, le decisioni mensili e le statistiche. Il terzo indica dove scrivere i prospetti aggregati. Per una verifica parziale si possono specificare solo le aree da controllare.

```sh
python verifica.py RADICE_F06 sim3 CARTELLA_CSV TR USA EU
```

## Decisioni e possibili anticipazioni

Il calendario è rigenerato dalle date. Per ciascun gruppo il controllo ricava i voti a 3, 6 e 12 mesi usando i saldi di H e I disponibili prima dell'inizio mese e confrontando i prodotti incrociati. Per N il punteggio è ricalcolato come logaritmo del prodotto fra il rapporto finale su iniziale e il minimo rapporto fra saldo e massimo precedente. La scelta usa da 12 a 24 mesi passati, con la priorità e la tolleranza previste. Le colonne N_H e successive contano le 70 scelte effettive dopo i 12 mesi iniziali.

Per L, V, D, C e A i rendimenti sono ricostruiti da 64 aperture e 63 intervalli, incluse le distribuzioni successive alla prima apertura e fino all'ultima. Il calcolo viene ripetuto su 42 intervalli per B e 84 per Q. Si verifica la presenza degli estremi e si controllano la disponibilità dei nomi e la rinormalizzazione dei pesi di H. Per S si controlla che la quota in L dipenda anche dal voto relativo su H. Tutte le quote mensili registrate, le medie di piano e i cambi devono coincidere. I pesi mensili misurano le decisioni, l'esposizione effettiva dipende dagli eseguiti.

Prima della prima divergenza di piano da H, i conti dinamici devono condividere con H tutti i movimenti e i saldi fino all'apertura della prima esecuzione diversa possibile. Si controllano anche la corrispondenza esatta di H con EJ di F06 e l'identità di I nelle 30 metà rispetto all'intero catalogo.

## Movimenti e saldi

La ricostruzione ordina gli eventi per strumento, calcola le quote dopo ogni movimento e le attribuisce alle aperture corrispondenti. Il saldo giornaliero è la somma di posizioni valorizzate all'apertura, cassa prima delle operazioni e distribuzioni maturate, escluse dalla cassa spendibile. I controlli impongono quantità intere, assenza di posizioni corte e di debito, compatibilità dei nomi con il piano ritardato e acquisti coperti dalla cassa di inizio giornata al prezzo limite maggiorato dei costi. Questa copertura riguarda gli eseguiti, la prenotazione delle richieste poi ineseguite rimane controllata all'interno del simulatore.

Per ogni giornata e strumento si sommano le quantità assolute degli ordini ordinari e degli stop. Si verificano entrambi i vincoli di volume, gli importi dei costi, il prezzo limite, le soglie di stop con riferimento di ingresso per i nuovi acquisti e gli sconti di prezzo sulle uscite urgenti. Per i rientri entro il blocco temporale successivi a stop eseguiti si richiede una conferma disponibile prima del piano. Si associano gli allarmi con quantità residue alle vendite urgenti successive, verificando l'esaurimento della capienza. L'indice detenuto solo come componente passiva è protetto. L'assenza di stop sull'indice in questo campione permette di riscontrare i giorni di sovrapposizione dei due ruoli dal piano iniziale.

Il controllo ripete le metriche e i rendimenti dei sottoperiodi. Lo scarto massimo ammesso sui saldi è 0,0000001 unità monetarie. Gli aggregati sono prodotti soltanto al superamento delle verifiche. La procedura parte dal calendario, dalle barre, dai piani H e dalle distanze di F06. Non ricostruisce i segnali a monte di F06 né certifica che i prezzi storici fossero effettivamente negoziabili.

## Esito della replica finale

Le 16 regole hanno superato le verifiche sui tre mercati. Il riscontro comprende 6.144 conti, 10.458.560 saldi e 5.246.759 movimenti simulati, inclusi 173.619 eseguiti di stop e 76.285 vendite urgenti in coda. Lo scarto assoluto massimo sul valore dei conti è inferiore a 0,000000000073 in valuta locale. Le disponibilità minime dopo un eseguito e i margini dopo la copertura degli acquisti sono positivi in ogni area. I controlli delle decisioni coprono 7.626 combinazioni di mese, gruppo e mercato, incluse 6.510 selezioni di N dopo il periodo iniziale. I dettagli sono in `totali.csv` e nei sei prospetti per area.
