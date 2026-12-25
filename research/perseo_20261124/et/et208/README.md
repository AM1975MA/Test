# ET208 · Che cosa resta di U109 quando si ricostruiscono le scelte?

25 dicembre 2026 · Chat ETF «ET208 su tutti e 5 i punti» · [Piano prima dei risultati](https://github.com/AM1975MA/Test/blob/eea20064b6e57cacea64dd31d36d0c5b94eae588/research/perseo_20261124/et/et208/PIANO.md) · [Conti](sintesi.csv) · [Confronti](confronti.csv) · [Controlli temporali](verifica_fold.csv)

**Tenere UNICA come riferimento.** Il selettore autonomo completo NE1 con U-A supera il momentum semplice in 85 dei 90 panieri TR. Contro l'autonomo precedente A le vittorie scendono a 27 e il CAGR del catalogo perde 9,00 punti nei 56 mesi esterni. Nessun vantaggio robusto. Il segnale più utile per il prossimo controllo è la classifica locale senza sostituzione automatica con gli equivalenti dei leader USA. La verifica della catena storica resta condizionata a fonti precedenti.

## 1. Ricostruzione delle 105 decisioni

La [verifica storica](storia/README.md) riproduce 82 formazioni mensili e 23 revisioni accettate su 29 proposte, da movimenti U90 archiviati. Rigenerando 659 movimenti fino al 2 novembre 2026 da segnali U75, nastro U87 di U44 e momentum, tornano 105 coppie e 104 ordinamenti su 105 alla precisione del CSV. Il 6 agosto 2024 una quasi parità inverte i nomi senza cambiare il saldo senza F7. A precisione piena cambiano dieci ordinamenti o coppie. L'11 febbraio 2025 cambia anche un nome. Nel controllo prima di F7 il CAGR passa dal 30,87% al 30,93%. [Sensibilità aggiunta dopo la prima lettura](precisione.csv).

Le date dichiarate precedono i piani. Le posizioni e gli stop U44, i segnali U75, i punteggi U76, parte dei gruppi U87 e le versioni storiche dei dati non sono certificati alla fonte. I risultati storici servono a spiegare la selezione. Nessuna di queste decisioni o date di revisione entra nel nuovo selettore. Il catalogo retrospettivo, le famiglie, i dati rettificati e le maschere ET182 non escludono distorsioni di sopravvivenza o revisione. Manca una prova indipendente con i dati disponibili all'epoca.

## 2. Primo disaccordo

Il 3 gennaio 2020, dalle informazioni del 2 gennaio, C segue il portafoglio U90. A usa il momentum locale a 63 sedute e gli equivalenti di XBI e XSD. Già prima di F7 le coppie sono disgiunte. Nei primi piani mensili non coincide mai l'intera coppia, 17/82 condividono un nome e 65/82 nessuno. In 79 mesi coincidono le date, il primo scarto tra date mensili è il 3 contro il 4 gennaio 2023. Prima revisione aggiuntiva il 3 aprile 2020. Nell'archivio privato storia/traccia105.csv e storia/primo.csv riportano le identità.

## 3. Contributi separati

- **Ranking locale.** Su 54 esiti esterni misurabili a 21 sedute, correlazione media di Spearman 0,0054 per momentum, 0,0410 per il modello annidato, 0,0525 per Ridge fisso 0,1. Nei 56 mesi il ranking annidato locale mensile con U-A rende il 18,58% contro −15,14% del momentum. In 54 confronti mensili con prezzi completi le coppie a pesi uguali migliorano 33 volte, +2,84 punti medi lordi. Lo scarto locale è misurato tra aperture dei piani, senza protezioni né costi.
- **[F7](f7/README.md).** Su 82 mesi A rimane invariata sul catalogo. In C cambiano quattro piani, due favorevoli prima delle difese. U-A passa da 30,87% a 33,00% e il calo da 29,63% a 26,02%. Nei panieri 14 vittorie, 26 sconfitte, 50 parità. F7 storico rimane una diagnosi separata, non entra nel fit autonomo.
- **Equivalenti.** Con riesame e stesso ranking annidato il passaggio da NL1 a NE1 sottrae 18,00 punti annui esterni, vince in 13/90. Su 76 intervalli osservabili a coppia diversa, vantaggio medio lordo −1,19 punti. Senza riesame lo scarto annuo è −12,92 punti. Il risultato dipende dal ranking di partenza. Con solo momentum, ME1 rende −3,29% contro −8,15% di ML1.
- **Settori.** A penalità 0,1 l'aggiunta delle due caratteristiche settoriali a RL0 porta il CAGR esterno da 25,82% a −3,96%, meglio in 2/90. La taratura interna sceglie la versione senza settori in 56/56 mesi. Diagnosi successiva con i soli nove leader settoriali anziché i 76 candidati USA, a parità di modello annidato. Con riesame il 3,68% scende al 2,56% e il calo al 23,24%, 54 vittorie su 90. Senza riesame il 5,66% sale al 7,50%, 57 vittorie. Evidenza mista.
- **Revisioni.** In C su 82 mesi, inserire le 23 revisioni porta il 24,66% al 33,00%, 88/90. Senza F7 il contributo è +6,85 punti. Il confronto rimuove i piani in esecuzione mantenendo la memoria del modello. Nel nuovo ramo il riesame aggiunge 3,10 punti esterni con ranking locale (43/90) e ne sottrae 1,98 con equivalenti (27/90). Le revisioni autonome hanno una regola propria. Nessuna somma dei contributi come cause indipendenti.

Nella diagnosi aggiuntiva senza F7, usare U91 a ogni rinnovo con un solo ripiego sulla coppia C di gennaio 2023 dà 15,22% sull'intera storia. Trasferire le priorità U90 cambia 61 coppie mensili e porta il CAGR a 24,02%. Calendario e gestione comuni. Resta condizionato agli archivi del donatore.

## 4. Walk-forward annidato

Il selettore legge le chiusure TR e USA anteriori al piano e richiede almeno 100 rendimenti validi su 126 e ultima chiusura valida. Le maschere intervengono nella scelta e le famiglie nella riserva. Nessuna performance dei 90 panieri entra nel fit. I titoli si sovrappongono a quelli del catalogo. Seconda seduta del mese e riesame facoltativo dieci sedute dopo se entrambi gli uscenti perdono i primi dieci e cambia la coppia. Per gli equivalenti si filtrano le maschere prima della ricerca U76, con almeno 26 intervalli, errore massimo 0,75 e correlazione minima 0,75. Leader USA per momentum a 63 sedute. Ripiego locale se l'equivalente manca.

Nove fattori in ranghi per data, rendimenti 5/21/63/126, volatilità 21/126, distanza dal massimo, rischio negativo e frequenza dei rialzi. Variante settoriale con momentum 21 e 63 del settore XL più correlato, pesato per correlazione positiva su 26 intervalli. Obiettivo di rango da chiusura della decisione alla chiusura 21 sedute dopo. Ogni data pesa uguale. Prima del fit e dell'uso di ogni esito interno trascorrono almeno cinque sedute dalla maturazione. Minimo osservato 18. Le finestre degli esiti consecutivi possono sovrapporsi, perciò l'inferenza usa blocchi temporali.

Primo fit con 12 gruppi a febbraio 2021. Per ogni mese esterno si confrontano sei sequenze interne progressive su tutte le origini maturate con previsione precedente, minimo 12. Criterio di Spearman medio. Il modello si ristima con i gruppi maturi, coefficienti congelati per l'intero mese. Prima della selezione interna si usa il momentum. Marzo 2022–ottobre 2026, 56 scelte. Penalità 0,01 in 5 mesi, 0,1 in 15 e 1 in 36. La nuova stima su righe individuali ha replicato 69 fit, 2.179 abbinamenti interni ed esterni e 56 scelte, errore massimo sui coefficienti inferiore a 7 × 10⁻¹⁵.

**Eccezione documentata.** Il controllo di numerosità ha fermato la prima esecuzione sul 4 dicembre 2023. Quattro rendimenti disponibili su 21 sedute. Il gruppo con al massimo dieci osservazioni è escluso da fit e validazione, senza eliminare il mese dal conto. Anche ottobre 2026 manca nella misura IC a orizzonte completo. Settembre è misurato solo dopo le decisioni. Undici tagli, inclusa la data iniziale senza piani, su dati troncati e futuri alterati, nessuno scarto. [Controlli del conto](conto/README.md) su 432 repliche di prefisso o alterazione e su 924 confronti ET207. I test verificano il codice e le informazioni caricate, non le revisioni precedenti alla costruzione degli archivi.

## 5. Conto TR con U-A

| Selezione | CAGR esterno | Calo esterno | Mediana 90 esterna | CAGR 82 mesi | Saldo 82 mesi |
|---|---:|---:|---:|---:|---:|
| ML0, momentum | −15,14% | 68,90% | −8,16% | −14,32% | 3.478 € |
| NE1, primaria | 3,68% | 35,91% | 4,61% | 1,06% | 10.744 € |
| A, precedente | 12,67% | 31,65% | 8,29% | 10,32% | 19.563 € |
| NL0, locale mensile | 18,58% | 39,26% | 13,64% | 7,71% | 16.614 € |
| NL1, locale con riesame | 21,68% | 34,76% | 13,15% | 11,61% | 21.186 € |
| RL0, Ridge fisso | 25,82% | 41,64% | 20,48% | 20,56% | 35.882 € |
| C, storico condizionato | 49,49% | 25,91% | 26,18% | 33,00% | 70.193 € |

10.738 conti principali, interi, 10.000 € il 2 gennaio 2020, ultima valorizzazione il 2 novembre 2026. Finestre esterne dalla prima apertura di marzo 2022, capitale e posizioni ereditati. Calo massimo fra aperture dal picco nella finestra. Commissione 1 €, margine temporaneo 5%, 15 pb per lato, stop +10 pb, dividendi lordi separati, imposte e liquidazione escluse. U-A conserva la gestione UNICA con stop adattivo. Il nuovo freno ammette eventi dai soli prezzi per isolare la selezione. Stima mensile a parametri fissi su eventi a cinque sedute già scaduti prima del mese. A e C usano le ammissioni originali. Con il freno comune A e C valgono 12,67% e 48,05% esterni.

Su NE1 lo stop U-A batte UNICA in 89/90, da −3,98% a 3,68% sul catalogo esterno. Il CAGR NE1 è −1,92% a costi variabili doppi, 5,12% a una seduta di ritardo, −0,75% combinando i due, 3,66% con tetto 1% sugli acquisti solo per stress. Due dei 583 ordini dell'intera traiettoria hanno volume giornaliero nullo. Con quantità fissate alla chiusura precedente e rifiuto integrale in caso di fondi insufficienti, il CAGR a 82 mesi passa dall'1,06% a −2,28%. La base ipotizza la prima apertura sia per dimensionare sia per eseguire. Nessun eseguito TR osservato.

12.000 bootstrap appaiati circolari di 6 mesi, banda simultanea al 95% dal massimo scarto standardizzato sui 27 confronti per finestra. Per NE1 contro ML0 da −27,27 a +64,91 punti. Per NL1 contro A da −66,79 a +84,80. I 90 panieri condividono date e strumenti. Rimuovendo i tre mesi di maggior vantaggio, a scelte ferme, NL1 perde il 37,31% cumulato relativo ad A, RL0 il 15,28%. Nessun avanzamento. Su date nuove verificare anzitutto il ranking locale contro A, costo e calo a pari rischio, mantenendo separata la verifica dei segnali a monte di U44.

## Replica e lettura

Dalla radice della replica privata ET207 con gli input EQ12 e EQ14, eseguire bash et208/replica.sh. Per ricostruire anche le sorgenti e le verifiche di F7 e U90 usare lo stesso comando passando il percorso al checkout storico e le dipendenze in [storia](storia/README.md) e [F7](f7/README.md). Conservare archivi e dati privati fuori dal repository. Impronte in input.sha256 e nelle tre sottocartelle. Le prove aggiuntive di precisione, esecuzione e selezione diretta dei nove settori sono diagnostiche. Non hanno modificato i parametri della prova.

Nelle sigle autonome M, R, S e N indicano momentum, Ridge 0,1, Ridge 0,1 con settori e selezione annidata. L mantiene i primi due locali, E cerca equivalenti. 0 solo mensile e 1 con riesame. I suffissi A, C e P identificano la fonte del freno, nofam disabilita la conferma per famiglia e noF7 annulla la sostituzione. CM è C solo mensile. Paniere 0 per il catalogo. Percentuali e cali in punti, saldi in euro. In piani.npz ogni riga riporta maschera, seduta, due ID, conferma e numero di equivalenti. Nei confronti la colonna gestione è quella del riferimento e il nuovo modello usa U-A. Le colonne senza3 riportano lo scarto cumulato relativo in percentuale. I dettagli di ordini, coppie, curve e abbinamenti dei fold sono nel pacchetto privato.
