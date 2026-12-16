# Perseo contro 1.000 scimmie

**ET63 e 63B · 16 dicembre 2026 · USA, Europa e Trade Republic**

**La prova più convincente riguarda la scelta della coppia europea.** Perseo individua due ETF che insieme battono spesso il caso. Quando deve decidere a quale dei due dare più peso o se sostituirne uno, il segnale diventa molto più incerto. Mantengo UNICA invariata. Nessun aggiornamento di produzione.

## Il confronto con il caso

Da gennaio 2022 a ottobre 2026, 51 mesi comuni osservabili su 58. Ogni scimmia sceglie ogni mese due ETF diversi e li tiene al 50% ciascuno fino al piano successivo. Lo stesso vale per i due titolari di Perseo. Calcolo rendimenti semplici lordi da apertura ad apertura. Questa misura isola la qualità dei nomi selezionati. I rendimenti reali del conto dipendono anche da pesi, costi, protezioni, cassa, rientri e cambi intermedi, tutti esclusi dal confronto.

| Rendimento medio per piano | USA | EU | TR |
|:--|--:|--:|--:|
| Coppia Perseo | 3,01% | 2,05% | 2,39% |
| Media di tutte le coppie osservabili | 0,52% | 0,40% | 0,43% |
| Vantaggio medio in punti | +2,48 | +1,64 | +1,96 |
| Mesi sopra la media | 33/51 | 33/51 | 28/51 |
| Probabilità storica di battere una coppia a caso in un mese | 63,0% | 65,8% | 55,3% |

Gli scarti usano i valori non arrotondati. La probabilità mensile si ottiene enumerando tutte le coppie osservabili per piano e facendo la media delle percentuali, con mezzo punto per i pareggi. Le 1.000 sequenze usano tutte lo stesso storico. Possono perdere tutte sull'intero campione anche se Perseo perde spesso nel singolo mese.

## Quanto conta la difficoltà del confronto

Quante sequenze su 1.000 eguagliano o superano il rendimento medio di Perseo sui rispettivi mesi osservati. Un numero basso favorisce Perseo. Le prime tre righe valutano la coppia. L'ultima valuta la capacità di ordinare i due titoli.

| Avversario | USA | EU | TR |
|:--|--:|--:|--:|
| Due ETF fra quelli con esito disponibile | 0 | 0 | 0 |
| Estrazione prima di conoscere l'esito | 0 | 0 | 0 |
| ETF simili per volatilità e andamento a 63 sedute | 1 | 0 | 55 |
| Scelta casuale fra i due titolari contro il favorito | 133 | 132 | 727 |

Il confronto sulla crescita composta delle sole date osservate dà 0, 0 e 1 sequenze almeno pari con estrazione anticipata. Con ETF simili ne risultano 5, 0 e 64. La somma dei log rendimenti riguarda le sole date osservate, senza interpolare i periodi assenti. L'abbinamento controlla due caratteristiche e può includere gli ETF scelti da Perseo. Restano possibili differenze di settore, leva, liquidità, valuta, correlazione e rischio complessivo.

## Incertezza e mesi estremi

Medie dei differenziali in punti percentuali per piano. Bande simultanee descrittive al 95% con blocchi di sei mesi, corrette per i dodici confronti del ciclo. Una banda che attraversa lo zero lascia incerto anche il segno del vantaggio.

| Confronto | USA | EU | TR |
|:--|--:|--:|--:|
| Coppia meno rosa | +2,48 [0,44 / 4,53] | +1,64 [0,45 / 2,83] | +1,96 [−1,12 / 5,03] |
| Coppia meno simili | +1,99 [0,22 / 3,76] | +1,55 [0,46 / 2,64] | +1,21 [−0,47 / 2,89] |
| Coppia meno due migliori a 63 sedute | +3,83 [−0,14 / 7,79] | +1,24 [−0,68 / 3,15] | +2,80 [−1,40 / 7,01] |
| Favorito meno secondo | +2,40 [−4,46 / 9,27] | +0,83 [−1,19 / 2,86] | −0,88 [−4,55 / 2,79] |

Il vantaggio EU rispetto ai simili rimane positivo anche con blocchi di tre e dodici mesi. Negli USA il limite inferiore scende sotto zero con blocchi di tre mesi. In TR resta sotto zero con tutte e tre le lunghezze. Per la coppia contro la rosa, togliendo i tre contributi migliori restano +1,30, +1,30 e +0,93 punti. Per il favorito contro il secondo restano −0,11, −0,01 e −2,23 punti. Le omissioni misurano la concentrazione del risultato. Il confronto con il semplice momentum non è risolutivo.

Il favorito, identificato dal maggior peso previsto nei piani originari, batte il secondo in 32, 29 e 22 mesi su 51. Nel sottoinsieme rigoroso di 30 mesi, in EU, 480 sequenze casuali su 1.000 fanno almeno altrettanto. In TR l'esito si ribalta rispetto al campione ampio e scende a 225. Eviterei sia di sovrappesare automaticamente il favorito sia di invertire il ranking TR.

## La previsione di un cambio utile

Il test F191 è distinto da quello sui titolari. Qui misuro quanto bene la probabilità assegnata a una proposta anticipi un vantaggio della coppia sfidante dopo il costo convenzionale. Includo tutte le proposte calibrabili con esito noto, anche quelle scartate.

| F191 | USA | EU | TR |
|:--|--:|--:|--:|
| Probabilità media prevista | 54,6% | 41,3% | 60,9% |
| Successi osservati | 8/21 | 5/15 | 10/19 |
| Errore Brier | 0,2691 | 0,2411 | 0,2509 |
| Brier della frequenza locale progressiva | 0,2725 | 0,2453 | 0,2676 |
| Permutazioni con Brier uguale o migliore su 1.000 | 661 | 966 | 223 |

Un Brier più basso è migliore. Una previsione costante al 50% dà 0,25. F191 migliora di poco o moderatamente rispetto alla frequenza locale progressiva sui tre mercati. In EU il Brier è migliore anche di 0,25, ma 966 rimescolamenti delle stesse probabilità fanno almeno altrettanto. La previsione media sotto il 50% può aiutare mentre l'assegnazione ai singoli mesi rimane debole. Con appena 15 proposte sarebbe prematuro dedurre una regola inversa. Nessuna delle 15 è stata accettata. Con il calendario esteso D191 il conteggio europeo scende a 550 permutazioni su 1.000. Le permutazioni rompono l'ordine temporale e hanno scopo diagnostico.

## Copertura e verifiche

- Il primo confronto uniforme richiede un esito disponibile, determinato a posteriori. Nel secondo si estrae dall'intera rosa prima di guardare l'esito. Se manca un prezzo si omette quel piano per entrambi, senza ripescare. Negli USA ogni sequenza ha 51 mesi, in EU da 50 a 51 e in TR da 45 a 51. Per gli ETF simili in TR le sequenze coprono da 46 a 50 mesi. In maggio 2023 un titolare TR non consente l'abbinamento.
- In TR a novembre e dicembre 2023 hanno esito 20 strumenti su 597 e 608. Escludendo quei due mesi in tutti i mercati, nessuna sequenza casuale uniforme pareggia Perseo sul rendimento medio. Fra le coppie simili lo fanno 4, 0 e 55 percorsi. In TR il vantaggio medio contro la rosa si riduce da 1,96 a 1,54 punti. Questa sensibilità ET63B segue la lettura del problema di copertura.
- Sui 51 mesi comuni i due titolari possono essere esterni alla rosa F159 del confronto. Esigendo entrambi i nomi nella rosa e identica scadenza nativa rimangono 30 mesi comuni aggiornati. Con ETF simili raggiungono Perseo 23, 0 e 97 sequenze. Imponendo anche i prezzi disponibili nell'archivio nativo precedente restano 28 mesi e 22, 0 e 100 sequenze. La separazione dei due campioni riconcilia la copertura di AD01C.
- L'analisi usa le scelte storiche dei piani principali. Ho verificato la corrispondenza di 174 coppie, preferenze e date con ET12, enumerato le alternative su 153 sezioni mercato-mese e ricalcolato i percorsi a partire dagli indici estratti. Replica esatta di 17 tabelle. Restano i rischi di selezione del modello sullo storico, strumenti sopravvissuti, revisioni e disponibilità all'epoca. Nessun periodo futuro intatto e nessuna nuova certificazione esterna.

## Come migliorerei la capacità predittiva

1. **Separare tre obiettivi.** Conservare la selezione della coppia come riferimento. Misurare a parte quale titolo convenga sovrappesare e il vantaggio netto atteso di sostituirne uno. Il 50/50 è il controllo per il peso e la coppia invariata è il controllo per il cambio.
2. **Studiare la stabilità del margine.** Per la stessa proposta ristimare il modello su blocchi di mesi passati, mantenendo nello stesso blocco le esposizioni condivise tra mercati. Registrare quante volte il vantaggio dopo costi rimane positivo e quanto cambia la previsione escludendo un singolo mese. Confrontare il risultato con il margine attuale, senza ottimizzare la soglia sul campione già visto.
3. **Richiedere conferma fuori campione.** Prima di ogni nuovo piano salvare coppia, direzione, stima del vantaggio netto, probabilità, incertezza e alternativa di mantenimento. Valutare errori contro frequenza storica e margine zero, poi l'effetto sul conto con costi e ritardo. Tenere visibili le date prive di esito. Qualunque promozione richiede nuovi dati.

## Replica e fonti

[Protocollo ET63](https://github.com/AM1975MA/Test/commit/3909c0678dcaeaa4e0d7767b2ff9ed54cc78d0e4) · [Sensibilità ET63B](https://github.com/AM1975MA/Test/commit/4e8d7ed28e69cc449be17bd2cd0f0f5ff686320b) · [Codice e 17 tabelle](https://github.com/AM1975MA/Test/tree/b8b8a520ce82f0e3c23fb2a35ab0ac05aa8e66e7/research/perseo_20261124/et/et63) · [Revisione AD01C](https://github.com/AM1975MA/Test/tree/e381b699b85ab17b4fc062970c536bdd3464102f/research/perseo_20261124/et/audit_data_20261216/) · [Controlli ET59](https://github.com/AM1975MA/Test/tree/69a1f5c37b81af8d8a96cbe1879e9ab87248bf28/research/perseo_20261124/et/et59).

Dalla radice tecnica research/perseo_20261124/et predisporre gli archivi privati ET12 e ET20 indicati in et63/inputs.sha256. Eseguire `bash et63/replica.sh` con Python 3.12.16, NumPy 2.3.5 e pandas 2.2.3. I file gzip suddivisi in parti si concatenano in ordine alfabetico, leggendo l'intestazione di ogni parte. Gli indici di estrazione partono da zero, i percorsi da uno. Per matched l'indice seleziona la coppia ordinata fra i dieci vicini di ogni titolare, escludendo coppie dello stesso strumento. Per favorite indica quale dei due titoli viene estratto. In summary lo scarto favorite è contro una scelta casuale tra i due, in bands è contro il secondo. Le bande usano 12.000 ricampionamenti per lunghezza di blocco e mantengono i vuoti del calendario.

Prezzi storici dai soli archivi del progetto. [Fonti ET46](https://github.com/AM1975MA/Test/blob/69a1f5c37b81af8d8a96cbe1879e9ab87248bf28/research/perseo_20261124/et/et46/Fonti.md) · **[Powered by Bigdata.com](https://bigdata.com)**. Simulazioni per ricerca, nessun ordine reale. Le performance passate non garantiscono rendimenti futuri.
