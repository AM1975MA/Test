# ET118B · Un modello migliore può essere penalizzato dalla vecchia soglia?

17 dicembre 2026 · [Protocollo](https://github.com/AM1975MA/Test/commit/2399fadec6c34fc239b4bfef29cf093cd68e3354) · [Decisioni congelate](https://github.com/AM1975MA/Test/commit/7827c08a47ed75c7e757491d0fc0815700f47459) · [Stime](out/local.csv) · [Decisioni](out/decision.csv) · [Contrasti](out/bands.csv) · [Conto ET118](../et118/README.md)

**Verdetto.** Conservare ET108 e ET111 come ipotesi per il differenziale USA. In EU e TR i dati non mostrano un miglioramento dell’errore di ET111. In nessun paniere è provato che la soglia abbia distrutto un vantaggio. Il campione permette di vedere come può succedere.

## Uno stimatore risponde a una domanda

Il previsore stima il rendimento dello sfidante meno quello del titolare fra aperture mensili. Il peso indica quanto capitale verrebbe spostato. Il preventivo misura il costo incrementale sul capitale. Il modulo della soglia riassume i punteggi passati. Solo la strategia combina queste risposte e decide. Un errore di data, strumento, orizzonte o tipo di risposta invalida il confronto. Le date interne sono quelle del pannello congelato. Non certificano la disponibilità esterna.

**Previsione.** Riduzione percentuale dell’errore quadratico medio contro ET105, sui 35 mesi con proposte osservabili in tutti e tre i panieri.

| Modello | USA | EU | TR |
|---|---:|---:|---:|
| ET108 | +5,44% | −5,77% | −0,45% |
| ET111 | +9,87% | −6,44% | −13,95% |

Le bande simultanee dell’errore includono zero nella controverifica ET118 a sei osservazioni. Negli USA anche il rango migliora da −0,172 a +0,084 e +0,183. Migliorare l'errore non garantisce di distinguere gli scambi più utili.

## Il confronto incrociato

Le soglie usano il 75° percentile dei precedenti punteggi netti per mercato, dopo almeno 12 proposte. Possono essere negative. Sono prove di compatibilità con scale diverse. Non c’è evidenza che UNICA abbia ottimizzato proprio queste soglie. Il controllo zero è separato. Ogni cella indica il margine medio in punti base di capitale per proposta, incluse le astensioni, dopo il costo preventivato. Non sono rendimenti annui.

| USA, 35 mesi comuni | Soglia ET105 | Soglia ET108 |
|---|---:|---:|
| ET105 | +10,9 su 4 cambi | 0,0 su 0 cambi |
| ET108 | +11,7 su 32 cambi | +33,6 su 12 cambi |
| Vantaggio ET108 | +0,8 | +33,6 |

Con ET108 invariato, ricalibrare la soglia riduce le perdite da cambi sbagliati da 182,1 a 61,2 pb per proposta. Le occasioni redditizie rifiutate salgono da 2 a 11 e il guadagno sacrificato da 24,8 a 123,7 pb. Effetto netto +21,9 pb. L’interazione vale +32,8 pb perché cambia anche il termine di confronto. L’intervallo simultaneo va da −99,5 a +165,1 pb. Escludendo i tre contributi migliori l’interazione diventa −38,8 pb. Estendendo il campione a tutte le 45 proposte USA con esito, ET108 passa da −44,1 a −6,9 pb, restando sotto ET105 con la sua soglia, +7,8 pb.

| Nuovo contro ET105 | Paniere | Entrambi con soglia ET105 | Entrambi con soglia nuova | Interazione | Ciascuno con la propria |
|---|---|---:|---:|---:|---:|
| ET108 | USA | +0,8 | +33,6 | +32,8 | +22,7 |
| ET108 | EU | -53,9 | -72,9 | -19,0 | -68,5 |
| ET108 | TR | -40,4 | +1,3 | +41,7 | +5,9 |
| ET111 | USA | +76,8 | +79,6 | +2,8 | +68,7 |
| ET111 | EU | -83,6 | -39,7 | +43,9 | -35,3 |
| ET111 | TR | -45,7 | -47,8 | -2,1 | -43,2 |

In TR il vantaggio relativo di ET108 cambia segno, ma entrambi i margini con la soglia nuova sono negativi. ET111 perde rispetto a ET105 in TR con entrambe le soglie a 6 e 12 osservazioni, con risultato incerto a 3. Nessuna delle sei interazioni esclude zero. La soglia nuova può ridurre un danno anche quando il modello prevede peggio.

**Replica.** Dalla cartella et eseguire bash et118b/replica.sh. Le 1.848 risposte alle 154 proposte escludono dati futuri in ogni prova di troncamento del pannello delle stime. Otto proposte senza esito restano fuori dalle medie. Verificate le 18 combinazioni di controllo, tre modelli, due soglie e tre panieri. Lo script usa gli input derivati di ET118. Il simulatore giornaliero non è stato rieseguito per le soglie scambiate. Per effetto di stop, peso e rientro consultare ET118. Non concatenare le due simulazioni come se fossero un solo percorso.
