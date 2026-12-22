# Paniere dinamico · Prototipo e proposta per ET197

**Stato.** Strumento di idoneità eseguito separatamente. Nessuna valutazione di rendimento sul paniere filtrato. [ET127](https://github.com/AM1975MA/Test/blob/adccb481ec294d2d54132c16d32827ac0bf1a73f/research/perseo_20261124/et/et127/README.md) segnalava interazioni fra rosa e ordinamento. ET163 e ET173 distinguono famiglie e disponibilità. [ET195](../et195/README.md) modificava il catalogo una volta per settore. Qui l'universo a disposizione di ORIG e F7 cambia nel tempo.

## Cosa fa il codice

La funzione scegli di [paniere.py](paniere.py) riceve data di decisione, calendario, matrice giornaliera dei controvalori, codici, famiglie note e precedenti ammessi. Usa solo righe con data anteriore alla decisione. Restituisce l’elenco, la copertura e i cambi. Per applicarlo a nuovi dati ricostruire i controvalori giornalieri come chiusura per volume nella valuta di conto. Le famiglie, la negoziabilità e gli strumenti cessati vanno registrati come risultavano alla data. Lo storico qui ha un catalogo e famiglie a posteriori.

Parametri dimostrativi scelti per il prototipo e privi di validazione economica.

1. Ogni inizio mese usare le ultime 60 sedute affidabili. Richiedere dati in 54 su 60, in 18 su 20 e nell'ultima. Una seduta con strumenti osservati sotto la metà della mediana delle 20 sedute precedenti è segnalata come anomala. Sospendere la selezione se è l'ultima disponibile. Saltare quelle interne e risalire di altrettante sedute. Questo controllo è stato aggiunto dopo avere trovato tre giornate quasi vuote nel dicembre 2023. Senza di esso, nel gennaio 2024 rimangono due ETF invece di 366. Il risultato originale è conservato nella colonna senzaControllo.
2. Richiedere un controvalore mediano a 20 sedute di almeno 150.000 euro. Deriva da un ordine di riferimento di 7.500 euro e da una partecipazione ipotetica del 5%. Gli assenti valgono zero nelle sedute affidabili. Il limite cambia passando un ordine o una quota diversi. È una misura approssimativa di volume, non una misura dello spread o della profondità.
3. Per famiglia tenere l’ETF idoneo più liquido. Un rappresentante già presente mantiene la precedenza finché il concorrente non ne supera il volume mediano di circa il 20%. Parità risolta per codice. Nessun segnale di acquisto, vendita o cambio di posizione deriva dal filtro.
4. Su 34 decisioni, da 351 a 598 rappresentanti, mediana 461,5. Dal secondo mese, 48 ingressi e 43 uscite mediani. Si tratta di variazioni dell'elenco, non di ordini. La replica con dati troncati alla vigilia produce gli stessi elenchi su 34/34 date. Non elimina distorsioni di sopravvivenza o revisioni nella fonte.

## Come capire se migliora il rapporto segnale/rumore

Proposta da registrare separatamente prima dei risultati. Mantenere identici calendario, modelli e costi e rifare tutti i passaggi successivi. Congelare all'inizio del mese, osservare settimanalmente, aggiornare solo a calendario salvo oggettiva indisponibilità. Per una posizione che esce dal filtro impedire nuovi incrementi, lasciare valide le uscite e le protezioni fino al rinnovo del piano. Analizzare il costo dei cambi forzati come variante distinta.

- Controlli con universo completo, sola qualità e liquidità, sola deduplicazione, combinazione, campioni casuali della stessa numerosità per data e gruppi di esposizione confrontabili. Tenere invariati gli strumenti disponibili nel tempo in ciascuna prova fino all’aggiornamento. Ripetere per UNICA, UO e X. Su USA ed EU solo trasferibilità.
- Distinguere la capacità di evitare titoli non negoziabili dalla capacità di prevedere. Per la seconda, misurare la correlazione per ranghi tra segnali e rendimenti futuri a 20 sedute, il differenziale dei primi dieci rispetto alla mediana delle famiglie e il rimpianto sui migliori esclusi. Confrontare anche il rapporto fra media e deviazione delle correlazioni mensili. Usare un voto per famiglia e solo esiti maturi.
- Misurare ordini, spread osservati, volumi, stop, settimane senza intervento, rotazione del paniere e del portafoglio, CAGR netto, calo, Sharpe, Sortino e dipendenza dai mesi migliori. Ricampionare blocchi di calendario comuni. Un miglioramento ottenibile restringendo a caso non dimostra l’utilità del filtro.
- Solo in una seconda fase verificare se la prevedibilità passata aggiunge informazione usando previsioni realmente archiviate, con esiti maturi e stime attenuate per famiglie giovani. Evitare di selezionare i vincitori storici. Restano aperti soglie, campione futuro e avvio della prova.
