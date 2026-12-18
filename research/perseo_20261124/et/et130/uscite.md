# ET130 · Quando uscire, quando rientrare

## Due esperimenti indipendenti

Le tre serie ET05, ET08 ed ET09 coincidono su 104 stop UNICA fra il 13 gennaio 2022 e il 30 ottobre 2026. Si usano 56 eventi USA, 10 EU e 38 TR prima di richiedere le aperture necessarie alla misura. Le quantità e i prezzi di uscita sono riconciliati. L'importo di ogni ordine include 15 punti base e un'unità monetaria. I due confronti sono condizionati all'evento storico, senza simulare la successiva evoluzione del conto. Non si possono sommare.

**L13 · Quanto si evita vendendo ora?** Il controllo F9 imposta lo stop il giorno prima, con ampiezza adattiva fra 5,5% e 12%. Lo porta al 5,5% in caso di allerta o se la probabilità di prosecuzione supera quella di rimbalzo di almeno 10 punti. La variante Concordanza attiva il 5,5% soltanto in allerta o se F9 e R9 concordano. Per R9 la probabilità di rimbalzo del modello ET09 deve essere inferiore di almeno 10 punti a quella del modello essenziale. L'allerta è un ribasso dell'indice di almeno l'8% rispetto al massimo di 63 sedute o almeno il 5% in cinque sedute, sull'ultima chiusura precedente. La concordanza richiede entrambi i segnali disponibili. In assenza di attivazione si mantiene la posizione per la misura locale.

Il prezzo di vendita è il minore tra soglia raggiunta e apertura. Si confrontano la cassa netta della vendita e il valore della posizione mantenuta all'apertura della quinta seduta successiva. Il saldo è espresso in punti base del controvalore allo stop UNICA. Se non si vende il saldo è zero. La regola che sospende la protezione espone a perdite che lo stop avrebbe potuto limitare. Manca una misura della perdita massima intraperiodo.

**L14 · Quanto si recupera rientrando dopo la stessa vendita?** Si ripristina lo stop UNICA per ogni evento, qualunque sia stata la decisione di L13. Il riferimento SHOCK_DEPTH usa la finestra lenta se la vendita è avvenuta con una perdita di almeno l'8% rispetto alla chiusura di riferimento, altrimenti quella veloce. Recupero rientra alla prima apertura dalla seconda alla sesta seduta successiva in cui l'ultima chiusura è in salita, è sopra la media mobile a cinque sedute e ha recuperato almeno metà del ribasso. In assenza di conferma resta in cassa. Il primo rinnovo o il limite di 21 sedute, se precedente, chiude l'osservazione. Un acquisto alla stessa data della chiusura è escluso.

Si detraggono le commissioni di acquisto e liquidazione. Il saldo è in punti base della cassa già al netto della vendita UNICA, rispetto al suo mantenimento senza interessi. Per preservare il confronto con ET126 si richiedono le aperture osservate per le precedenti regole e per il nuovo ingresso. Gli eventi in cui il rinnovo arriva troppo presto per acquistare restano nel campione a saldo zero.

## Replica e lettura

Da `research/perseo_20261124/et` eseguire `python3 et130/uscite.py --lock` e poi `python3 et130/uscite.py --score`. Il modulo [ET126](../et126/exit/compare.py) verifica le impronte degli archivi privati ET05, ET08 ed ET09 in `inputs/ETF` o `inputs`. Il [registro delle decisioni](lock/uscite.csv) usa indici di evento anonimi. Le date dei rientri sono calcolate in sequenza dopo la vendita, usando le sole chiusure già osservate. Nessun prezzo di mercato grezzo viene pubblicato.

La [misura principale](out/uscite.csv) pesa allo stesso modo i mesi con casi valutabili, aggregando prima gli eventi del mese di attivazione. La [diagnosi per evento](out/uscite_eventi.csv) pesa ogni evento allo stesso modo. Il peggior decile comprende il numero di osservazioni arrotondato per eccesso per ciascuna regola. L'omissione rimuove i tre eventi con il differenziale più favorevole al candidato. Un cambiamento d'uscita è una vendita aggiunta o evitata oppure un diverso prezzo eseguito. Per il rientro conta la diversa data o la permanenza in cassa.

## Esiti

**Mantenere F9 e SHOCK_DEPTH come confronti di ricerca.** Le medie della tabella attribuiscono pari peso ai mesi in cui si osserva almeno un evento valido del paniere. Sono punti base sulla posizione per L13 e sulla cassa dopo la vendita per L14. Una differenza positiva favorisce la variante. In ogni confronto il riferimento elementare vale zero.

| Layer | Mercato | Eventi | Mesi | Controllo | Variante | Differenza | Decisioni cambiate |
|---|---|---:|---:|---:|---:|---:|---:|
| L13 | USA | 55 | 32 | 60,31 | −22,98 | −83,29 | 16 |
| L13 | EU | 10 | 7 | 40,99 | 31,76 | −9,23 | 4 |
| L13 | TR | 36 | 21 | 24,85 | 59,76 | +34,92 | 12 |
| L14 | USA | 55 | 32 | 266,06 | 250,00 | −16,07 | 34 |
| L14 | EU | 10 | 7 | 381,88 | 133,26 | −248,62 | 6 |
| L14 | TR | 34 | 20 | 422,48 | 240,97 | −181,51 | 22 |

**L13.** Concordanza riduce le uscite effettive da 58 a 26 su 101, con 16 vantaggi e 16 svantaggi rispetto a F9. In TR migliora in dieci dei dodici casi divergenti. Pesando ogni evento allo stesso modo, il vantaggio TR è di 32,88 pb e scende a −8,10 pb esclusi i tre contributi più favorevoli. In EU il saldo di Concordanza contro mantenimento passa da +31,76 pb per mese attivo a −48,23 pb per evento. I soli sette mesi attivi non consentono di generalizzare il risultato. L'eventuale utilità del segnale di concordanza rimane limitata a una verifica futura in TR, a parità di frequenza delle uscite e con controllo del rischio intraperiodo.

**L14.** Recupero esegue 44 rientri invece di 84 su 99 casi comuni. Fra le 62 decisioni cambiate, 24 migliorano e 38 peggiorano il saldo. Il peggior decile per evento migliora in ciascun paniere. Negli USA passa da −1.412 a −386 pb. Il candidato ha però molta meno esposizione e sacrifica parte del recupero medio in tutti e tre i mercati. Il beneficio nella coda richiede un confronto a pari tempo investito prima di attribuirlo al segnale.

Nessun caso aggiuntivo è stato escluso rispetto a ET126. I sei valori medi per evento dei controlli coincidono con quelli archiviati entro 0,000001 pb. I 101 risultati di Concordanza e i 99 risultati di rientro sono stati ricontrollati anche con calcolo in rapporti di prezzo e commissioni della vendita originaria. Le finestre possono sovrapporsi. Questa verifica è retrospettiva e non modifica il conto UNICA.
