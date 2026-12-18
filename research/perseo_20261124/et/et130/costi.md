# ET130 · Preventivo ed esecuzione

## L10 · Quanto costa il trasferimento all’apertura?

La previsione riguarda le commissioni aggiuntive rispetto al piano UNICA invariato, in punti base del capitale prima degli ordini. La differenza può anche essere negativa quando lo spostamento riduce il controvalore degli ordini già previsti. In ogni mese idoneo si prova in entrambi i versi il trasferimento del 10% della quota congiunta tra i due titolari. Lo stato iniziale, la data, i limiti di rischio, gli ordini necessari e le condizioni del simulatore D2 restano quelli di [ET126](../et126/costi/README.md).

- ET96 valorizza le posizioni all’ultima chiusura nota e calcola il costo differenziale dei due ribilanciamenti.
- La variante usa le ultime 63 sedute anteriori. In ogni seduta con apertura e ultima chiusura valide per tutte le posizioni detenute, applica simultaneamente i rapporti apertura/chiusura ai controvalori correnti. Ricalcola capitale e commissioni nei due piani mantenendo fissi i vincoli. Prevede la mediana delle differenze relative. Con meno di 21 sedute complete mantiene ET96.
- Il controllo semplice prevede un costo aggiuntivo nullo.

L’errore assoluto è misurato sulla differenza effettiva delle commissioni simulate alla stessa apertura, in rapporto al medesimo capitale iniziale. Si media prima nei due versi e poi tra mesi. Sono esclusi gli stop della stessa seduta e i costi successivi.

## L15 · Quanto dista la composizione realizzata dal bersaglio vincolato?

I 58 piani UNICA per paniere includono anche i mesi in cui non si interviene sul peso dei titolari. All’apertura programmata, dopo le commissioni e prima degli stop, si calcola metà della somma degli scarti assoluti tra pesi effettivi e richiesti, inclusa la cassa, in punti base. Valori inferiori a 10⁻⁸ pb sono arrotondati a zero nella sintesi.

Il motore può lasciare inalterate le quantità se i pesi obiettivo sono rimasti fermi. La variante corregge il residuo in queste sole aperture, a stato iniziale comune. Rispetta i blocchi e richiede prezzi osservati per ogni linea necessaria. Risolve il budget al netto di una unità monetaria per ordine più 15 pb sul controvalore. Misura separatamente commissioni, numero di ordini e controvalore lordo movimentato. Gli interventi ipotetici non si propagano al piano successivo. La modifica si valuta sullo scarto, mentre la sua convenienza economica richiederebbe una simulazione del percorso successivo.

Un controllo complementare ricostruisce anche per i trasferimenti L10 le quantità da tutti gli ordini firmati e la cassa residua, verifica data e prezzo, riconcilia NAV e commissioni e confronta l’allocazione con il bersaglio congelato prima dell’apertura, con tolleranza 10⁻⁵ pb. I risultati riguardano il simulatore a quantità frazionarie. Restano da verificare la negoziabilità effettiva, gli spread denaro-lettera, la profondità di mercato e l’effetto dei lotti interi.

## Replica

Dalla cartella di ricerca con gli [input ET126](../et126/costi/inputs.sha256) disponibili, eseguire `python3 et130/costi.py --lock` e poi `python3 et130/costi.py --score`. Il programma controlla le impronte delle dipendenze, ricostruisce la traiettoria UNICA D2 e confronta i saldi con ET118. Il [registro dei preventivi](lock/costi.csv) contiene le previsioni preapertura, il numero di scenari utilizzabili e gli obiettivi delle due linee nell’ordine originario del piano. Le [misure mensili](out/costi.csv) conservano anche i mesi locali fuori dal campione appaiato. I dettagli contengono le [commissioni di apertura](out/costi_apertura.csv) e lo [scarto di esecuzione](out/costi_esecuzione.csv).

## Esiti locali

| Misura | USA | EU | TR |
|---|---:|---:|---:|
| L10 · mesi con preventivo | 54 | 57 | 56 |
| ET96 · errore assoluto medio, pb | 0,016251 | 0,007710 | 0,007839 |
| Mediana dei costi · errore assoluto medio, pb | 0,017726 | 0,007758 | 0,008420 |
| Zero · errore assoluto medio, pb | 0,789266 | 0,698300 | 0,750696 |
| L15 · distanza D2 media sui 58 piani, pb | 0,9255 | 4,4969 | 1,9256 |
| Distanza dopo il riallineamento, pb | 0 | 0 | 0 |
| Piani modificati su 58 | 1 | 2 | 2 |
| Ordini aggiuntivi | 2 | 4 | 4 |
| Costo aggiuntivo medio sui 58 piani, pb | 0,01339 | 0,05507 | 0,08061 |
| Controvalore aggiuntivo medio sui 58 piani, pb | 1,8576 | 8,9938 | 3,8508 |

**L10.** Conservare ET96. Sui mesi disponibili per ciascun mercato la mediana peggiora leggermente l’errore ovunque. Nei soli 51 mesi comuni riproduciamo gli errori ET96 di 0,017207 / 0,007406 / 0,008201 pb. La variante ottiene 0,018768 / 0,007389 / 0,008847 pb. Il piccolo vantaggio europeo dipende dal campione. I preventivi hanno da 56 a 63 scenari validi e nessun ripiego. La differenza fra preventivi supera 10⁻⁵ pb in 19 / 16 / 16 casi.

**L15.** Il riallineamento chiude gli scarti residui in cinque piani su 174. Il caso maggiore, EU di aprile 2025, aveva uno scarto di 214,70 pb e richiede ordini per 430,20 pb con 1,60 pb di costi. Per ogni paniere, omettere i tre mesi più favorevoli elimina l’intero miglioramento. Conservare il riallineamento come opzione tecnica se serve replicare esattamente il bersaglio. Mancano nuovi casi e una valutazione del beneficio economico. Il controllo separato dei 334 trasferimenti ET96, inclusi 306 interventi su mesi comuni, riconcilia 1.140 ordini di apertura simulati. Lo scarto massimo rispetto agli obiettivi preapertura è inferiore a 3,71 × 10⁻¹¹ pb.
