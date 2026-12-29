# F08 · Verifica indipendente dell’apprendimento

La verifica riguarda le graduatorie. Usa le chiusure corrette F29 e ricostruisce i nove indicatori su finestre di 127 righe. Alla seconda seduta del mese la finestra termina sulla chiusura precedente. Ogni data entra nell’apprendimento solo se almeno undici ETF densi hanno un esito valido tra le chiusure a distanza di 21 sedute e sono trascorse altre cinque sedute.

## Il selettore ha potuto intervenire nel 2021?

Su TR la prima stima Ridge è del 2 febbraio 2021. Da quel giorno fino ad agosto, A usa obbligatoriamente R perché le graduatorie con un esito maturo sono meno di sei. Solo dal 2 settembre A può scegliere in autonomia. Nel 2021 adotta C in tutte e quattro le revisioni rimanenti. Questo restringe la parte della debolezza iniziale su cui il selettore adattivo poteva incidere. La scelta di due modelli diversi non implica necessariamente due ETF diversi o un movimento sul conto.

| Catalogo | Prima stima | Prima scelta libera | Primo modello diverso da R | Scelte libere R / D / G / C |
|---|---|---|---|---|
| TR | 02/02/2021 | 02/09/2021 | 02/09/2021 | 22 / 2 / 13 / 25 |
| USA | 02/02/2021 | 02/09/2021 | 02/09/2021 | 25 / 27 / 8 / 2 |
| EU | 02/03/2021 | 02/11/2021 | 02/02/2022 | 40 / 15 / 5 / 0 |

Sui 93 universi, 5.697 delle 6.386 decisioni di A hanno almeno sei date mature. Le altre 689 sono vincolate al controllo R. Nel CSV le colonne delle scelte complessive includono soltanto le decisioni libere. Le colonne del 2021 includono anche il periodo vincolato a R e partono dalla prima stima disponibile.

## Riscontro sui 93 universi

[Dettaglio aggregato per catalogo e metà](verifica_apprendimento.csv). Controllati 1.753.312 punteggi per modello. Lo scarto assoluto massimo fra R e il riferimento F02 è inferiore a 2,39 × 10⁻¹⁵. Lo scarto fra i punteggi dei quattro modelli F08 e la ricostruzione indipendente resta sotto 4,09 × 10⁻¹⁵. I pesi coincidono. Nessuna discrepanza fra le prime coppie o nella scelta del selettore. Il distacco minimo fra la fine dell’esito e il suo utilizzo è di 17 sedute per la stima e 18 per il selettore.

## Controlli

- Il calendario è confrontato con F06 e F02. L’ordine dei nomi F29 deve coincidere con quello di W17. Per ogni metà viene verificata la complementarità con l’altra metà della stessa divisione e la coincidenza con la maschera F02. Gli archivi delle previsioni F02 sono controllati tramite SHA-256.
- I ranghi vengono ricavati contando per ciascun valore quanti dati di riferimento sono inferiori e quanti non superiori. La stessa trasformazione proietta gli ETF con copertura parziale, con la correzione di qualità W28. Soltanto i titoli densi contribuiscono alla stima.
- Per ogni data matura una fattorizzazione QR riduce la matrice dei regressori centrati e dell’esito, divisa per la radice della numerosità. I blocchi vengono moltiplicati per la radice del peso temporale. Il verificatore risolve un problema di minimi quadrati aumentato con nove righe per la penalizzazione Ridge. Questo percorso usa direttamente i regressori e non richiama il modello di F08.
- Per R si controllano coefficienti alle tre penalizzazioni di W17 e F02, prime coppie dense W17, prime coppie estese F02 e punteggi estesi per la penalizzazione 0,1. Per F08 si ricalcolano condizioni storiche, pesi temporali, coefficienti e punteggi di R, D, G e C. L’ordinamento stabile dei punteggi archiviati deve restituire esattamente le coppie registrate. Nel confronto con le coppie degli archivi precedenti si contano separatamente eventuali inversioni fra punteggi distanti meno di 10⁻¹⁰.
- Per verificare A si leggono le previsioni già emesse dagli altri quattro modelli. Un secondo ciclo rende disponibili i loro esiti con lo stesso distacco di 21 più cinque sedute. Se manca un esito di una coppia la data è esclusa per tutti. Il verificatore ricalcola correlazioni e ranghi con valori medi per i pareggi, controlla i mesi ammessi nella finestra di dodici e la scelta a partire da sei date. Verifica anche l’identità di pesi, coefficienti, punteggi e coppie fra A e il modello scelto.

Il controllo riproduce le regole registrate sui dati storici disponibili. Non verifica la completezza dei cataloghi all’epoca della decisione o la negoziabilità dei singoli strumenti.

## Replica

Eseguire con le asserzioni attive. I quattro argomenti sono la radice dei dati estratti di F29, W17 e F02, la radice del fascicolo F06 estratto, la directory delle stime private F08 e il CSV da scrivere. I file delle stime rimangono privati.

```bash
python3 -B verifica_apprendimento.py tmp8/data orig sim8 verifica_apprendimento.csv
```
