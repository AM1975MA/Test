# F04 · Cosa cambia dopo la correzione del calendario

29 dicembre 2026 · Chat ETF «Chiarimento su W21», seguito «Risolvi tutto» · [Sei verifiche previste](https://github.com/AM1975MA/Test/blob/39dcbff17eb1da40c58485f720823297d139ca17/research/perseo_20261124/et/f04/PIANO.md) · [Registro delle 685 schede](copertura.csv) · [Conti](sintesi.csv) · [Replica](REPLICA.md)

**BP resta il riferimento di ricerca.** H guadagna di più su TR nel caso centrale. Cambiando le condizioni di esecuzione il vantaggio si può invertire e nessuna delle 24 bande principali esclude zero. Restano da provare sia la disponibilità dei dati a ogni decisione sia la liquidità in apertura. Non è giustificato modificare la strategia operativa. W21-N è una verifica separata.

Simulazione con 10.000 € su TR ed EU e 10.000 dollari negli USA. Da gennaio 2020 all'apertura del 2 novembre 2026, 82 mesi. Crescita annua composta al netto dei costi ipotizzati, prima delle imposte. Cali massimi misurati alle aperture. BP vota fra le coppie distinte di nove proposte Ridge e quattro storiche. Dopo l'avvio comune H conserva il blocco storico, R conserva il blocco Ridge. Il singolo ETF ampio TR è IE00B5BMR087, acquistato nel modello il 30 gennaio 2020. Il risultato passivo include la liquidità residua.

| TR, calendario esteso | CAGR H | CAGR BP | CAGR ETF | Calo H | Calo BP | Saldo H | Saldo BP |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centrale, 1 seduta | 20,92% | 16,65% | 13,43% | −27,56% | −29,30% | 36.633,44 € | 28.653,90 € |
| Centrale, 2 sedute | 24,86% | 22,07% | 13,43% | −26,97% | −26,86% | 45.588,12 € | 39.061,78 € |
| Stress, 1 seduta | 14,04% | 7,67% | 13,42% | −26,38% | −30,15% | 24.542,11 € | 16.573,93 € |
| Stress, 2 sedute | 10,02% | 11,12% | 13,42% | −31,32% | −24,76% | 19.208,17 € | 20.549,87 € |

Con una seduta il vantaggio centrale di H su BP è di 4,27 punti di CAGR. H prevale in 18 delle 30 metà TR con scarto mediano di +1,69 punti. Con due sedute scende a 14 e la mediana diventa −0,18 punti. Nel 2022 H perde il 15,06% e BP guadagna il 5,88%. Da gennaio a ottobre 2026 H guadagna il 16,45% e BP il 23,45%. La prova su due sedute misura la sensibilità al ritardo. Scegliere ora il ritardo più redditizio introdurrebbe una scelta a posteriori.

| Centrale, una seduta | CAGR H | CAGR BP | Differenza, punti | Vittorie di H nelle metà | Mediana, punti |
|---|---:|---:|---:|---:|---:|
| TR | 20,92% | 16,65% | +4,27 | 18/30 | +1,69 |
| USA | 47,64% | 38,51% | +9,13 | 22/30 | +5,70 |
| EU | 12,30% | 9,07% | +3,23 | 12/30 | −0,65 |

Lo scarto di crescita logaritmica annua TR ha una banda simultanea al 95% da −13,71 a +20,90 punti nel caso centrale a una seduta. La misura è distinta dal differenziale di CAGR. Si ricampionano mesi appaiati in blocchi di sei mesi con 10.000 estrazioni, ripetendo con tre e dodici. La correzione simultanea copre 60 confronti per periodo, lunghezza del blocco, calendario e ritardo. Resta fuori la selezione storica fra esperimenti. [Una seduta](esteso1/bande.csv) · [Due sedute](esteso2/bande.csv) · [Risultati annuali](esteso1/anni.csv) · [Concentrazione](esteso1/concentrazione.csv)

## 1. Ricostruzione di W13 e dipendenze

Ripetuti da W10 a W15 rispettivamente 45, 14, 31, 31, 51 e 47 esiti. **219 su 219 identici.** W10 include la ristima Ridge e gli obiettivi storici. W13 conserva 29 ingressi identici su 31. Per ridge_full.csv.gz e pairs.pkl le fonti alternative concordano su 1.023.456 valori completi e 677.370 valori delle serie troncate. La ricostruzione riproduce le calibrazioni F7 e gli esiti a valle. Le due copie originali restano ignote. È impossibile stabilire se la differenza riguardasse solo il contenitore.

Dei 10.017 riferimenti locali iniziali, 9.534 erano già verificati. Fra i 483 riesaminati, inclusi i 391 inizialmente irreperibili, 481 sono identici e due hanno una ricostruzione. Il totale di 10.015 corrispondenze conta riferimenti, anche ripetuti. [Versioni e limiti](versioni/README.md) · [483 controlli](provenienza/manifesti.csv) · [Risultati rigenerati](provenienza/ripetuti.csv)

## 2. Che cosa era disponibile a ogni decisione

Su 271 eventi, 269 attivi, le date controllate rispettano la sequenza prevista. Nessun evento ha una ricevuta storica completa. Il catalogo TR deriva da una rilevazione del 3 dicembre 2026. La suddivisione W17 usa informazioni fino al 2023 anche per il 2020. Le 90 metà si sovrappongono. Togliendo l'integrazione successiva di due serie USA cambiano 14 coppie U109 su 82. Queste prove misurano la sensibilità a fonti già note.

La versione archiviata applicava la correzione EU a valle. Estenderla alla selezione U94 modifica cinque coppie su 82 anche dopo F7. Ripetendo le selezioni dipendenti e la stima S11 comune alle aree, cambiano tre decisioni su 43 nel catalogo TR. Con una seduta il CAGR TR passa dal 20,60% al 20,92% per H e dal 16,91% al 16,65% per BP. Conserviamo entrambe le versioni. Le distanze e le altre serie esterne rimangono congelate. Le 33 tabelle generate sul controllo temporale coincidono alla seconda esecuzione. [Fonti e limiti](tempi/README.md) · [S11](provenienza/s11.csv) · [Effetti sui conti](impatto.csv)

## 3. Esecuzione e riscontro indipendente

Al momento dell'invio si impegnano le disponibilità prima di incassare le vendite, per quote intere al limite del 102% della chiusura precedente più costi. Commissione di una unità monetaria, 15 punti base per lato e 10 ulteriori sugli stop. Limite del 10% del volume mediano delle 20 sedute precedenti. Nello stress si usano 30 punti base per lato, 50 ulteriori sugli stop e limite dell'1%. Una seconda seduta ritarda segnale e difese, con dimensionamento aggiornato alla vigilia.

Il volume finale della giornata limita ancora a posteriori gli eseguiti simulati e quindi i saldi successivi. La sola mediana consente anche movimenti superiori al volume osservato. Rimane una diagnosi esclusa dal confronto principale. I due estremi provati per i minimi mancanti EU cambiano alcune metà, lasciando invariati i cataloghi interi esaminati. Nessun eseguito del broker è attestato.

Riconciliati 7.488 percorsi comprese le diagnosi, 12.984.192 saldi giornalieri e 3.635.828 movimenti. Lo scarto massimo fra saldi è inferiore a 7,28 × 10⁻¹² unità monetarie. I 1.872 percorsi archiviati a una seduta coincidono con F03. [Riconciliazione](controlli.csv) · [Minimi EU a una seduta](esteso1/minimi.csv) · [Due sedute](esteso2/minimi.csv) · [Verifica della versione archiviata](revisione/LEGGIMI.md)

## 4. Registro storico

Riesaminate le 685 schede e aggiornate 76 classificazioni o relative evidenze. I livelli sono cumulativi fra F03 e F04. La [scheda individuale](copertura.csv) specifica l'oggetto controllato.

| Livello massimo raggiunto | Schede |
|---|---:|
| Procedura principale rieseguita da input congelati | 28 |
| Riesecuzione con due input ricostruiti, W13 | 1 |
| Ricalcolo parziale | 240 |
| Sole date | 27 |
| Solo documentazione | 385 |
| Nessuna prova individuale, ET01–ET04 | 4 |

Delle 27 lacune iniziali, 14 hanno una riesecuzione, 8 un ricalcolo parziale e OLC49 una menzione in OLC50 senza protocollo o risultato individuale. L'attribuzione di OLC40 è indiretta. Per ET01–04 serve una fonte primaria identificabile. [Recupero storico](origini/README.md)

Verificati 18.926 risultati da saldi e movimenti in W17, W20, W23, W26, W28 e W29, limitatamente ai campi disponibili. Per W29 si confrontano crescita, calo e numero di movimenti. Le due copie PDF di W26 coincidono per testo estratto e resa a 180 dpi. W32 e W35 hanno ciascuno 93 archivi di stima e un riepilogo identici. Ripristinate 1.170 matrici di coefficienti W35 mancanti nelle copie compatte. Restano fuori da queste ultime verifiche i conti a valle. [Riscontri](riconti.csv) · [W26](W26_PDF.csv) · [W35](provenienza/W35.csv)

## 5. Correzioni di regola e di rendicontazione

Lo spareggio F02 dà precedenza a Ridge quando è fra i primi a pari merito. Il confronto esatto dei ranghi su mesi comuni evita differenze dovute alla precisione numerica. Su 6.386 revisioni e 279 tagli cambiano 79 voti in 65 revisioni USA. Nei 32 casi interessati con due gestioni, con prenotazione cambiano 28 ordini nella gestione fissa e 25 in quella adattiva. Nessun saldo dei tre cataloghi interi cambia. [Regola](regola/precedenza.py) · [Scelte](regola/esito.csv) · [Conti con prenotazione](regola/prenotata.csv)

Il saldo centrale dell'ETF ampio TR è **23.654,50 €**. Il valore di circa 23.301 € comunicato nel riepilogo precedente era errato. Il CAGR del 13,43% rimane corretto. Per M126 USA in stress il CAGR di −4,045424601% si arrotonda a −4,05%, anziché −4,04%. [Verifica dei valori F03](revisione/cifre_F03.csv)

## 6. W21 e condizione per riaprire la decisione

W21 storico ha 109 esiti riconciliati. La taratura congiunta perde contro D in 24 delle 30 metà TR. [Risultati W21 e W22](../f03/README.md). Il collaudo W21-N confronta D, XD101 e Ridge 50/50. Su 837 percorsi storici e 187.750 movimenti ci sono **zero mesi prospettici completi**. Restano vuote le 279 righe di prova. Il filtro supplementare richiede orari esatti, calendario indipendente, dati depositati e ricevute autentiche. Superati 18 casi sintetici. Il primo intervallo candidato va dal 4 gennaio all'apertura del 1° febbraio 2027, subordinato a calendari effettivi e depositi tempestivi. [Controllo aggiuntivo](revisione/ricevute.py) · [Protocollo storico](../w21n/README.md)

Per riesaminare H servono universi fissati in anticipo, fonti datate prima di ciascuna decisione, dati di liquidità in apertura ed eseguiti verificabili su date nuove, con un protocollo dedicato. Il confronto W21-N da solo non risolve la domanda su H. Nessuna modifica in produzione.
