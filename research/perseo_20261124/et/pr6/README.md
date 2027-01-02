# PR6 · G6B e RQK sul paniere TR

2 gennaio 2027 · [Mandato](PIANO.md) · [Replica](REPLICA.md) · [Confronto precedente](../pr5/README.md)

## Paniere completo

Il riferimento resta G6B a due sedute. In tutti i casi si simulano 10.000 € il 2 gennaio 2020, fino all’apertura del 2 novembre 2026, prima delle imposte. Stesse tariffe per ogni eseguito, 1 € più lo 0,15%, con un ulteriore 0,10% sulle uscite protette. Quote intere e nessun tetto legato ai volumi. I costi totali variano con importi e numero di eseguiti. Le tre colonne dei mesi riportano rendimenti composti sui gruppi fissi di PR5.

| Ritardo | Modello | 22 difficili | 47 ordinari | 13 forti | Saldo | RQK meno G6B |
|---|---|---:|---:|---:|---:|---:|
| 2 | G6B | +1,37% | +27,55% | +578,26% | 87.692 € | |
| 2 | RQK | +6,92% | +27,03% | +578,57% | 92.162 € | +4.470 € |
| 1 | G6B | −3,39% | +27,58% | +823,57% | 113.840 € | |
| 1 | RQK | +4,41% | +27,47% | +822,73% | 122.812 € | +8.971 € |
| 0 condizionato | G6B | −6,91% | +43,70% | +732,69% | 111.381 € | |
| 0 condizionato | RQK | +4,47% | +43,37% | +732,98% | 124.766 € | +13.385 € |

A due sedute RQK guadagna 5,55 punti sui 22 e 0,32 sui 13, cede 0,51 sui 47. A una seduta gli scarti sono +7,80, −0,84 e −0,11 punti nello stesso ordine. A zero sono +11,39, +0,29 e −0,32 punti. RQK migliora il saldo e rende positivo il rendimento cumulato dei 22 in tutti i casi. A zero sono positivi 12 mesi su 22 contro 11. L’obiettivo sui 47 rimane aperto.

## Media dei 30 sottopanieri

Trenta conti separati da 10.000 €, organizzati in 15 coppie di metà, con sovrapposizioni fra coppie. Si calcola prima ogni rendimento composto e poi la media aritmetica dei 30 risultati. Gli scarti derivano dai risultati prima dell’arrotondamento.

| Ritardo | G6B | RQK | Differenza | RQK avanti | 22 G6B → RQK | 47 G6B → RQK | 13 G6B → RQK |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2 | 36.600 € | 36.701 € | +101 € | 16/30 | −10,35 → −10,00% | −18,10 → −17,91% | +408,72 → +406,21% |
| 1 | 39.459 € | 39.286 € | −172 € | 11/30 | −14,61 → −13,76% | −11,32 → −11,95% | +428,89 → +425,36% |
| 0 condizionato | 35.104 € | 35.472 € | +369 € | 18/30 | −20,76 → −19,18% | −5,82 → −6,62% | +379,83 → +379,63% |

A zero, in nessuno dei 30 sottopanieri i 22 chiudono in positivo per l’una o l’altra strategia. La media del saldo evidenzia un vantaggio piccolo, che cambia segno a una seduta.

## Quando si può eseguire

Per il piano del giorno h il ritardo 0 assume l’apertura di h, il ritardo 1 la successiva, il 2 la seconda successiva. Sono ipotesi del simulatore. I dati di mercato verificati per la scelta si fermano entro la vigilia. Apertura e minimo del giorno simulano esecuzione e protezione. RQK usa i volumi passati come segnale. La quantità negoziabile resta libera.

Le 106 formazioni di H sul completo hanno data interna precedente. [HTR1](https://github.com/AM1975MA/Test/blob/eeab683358394ff574b87ba7a7ddfcab4c5e1cfe/research/perseo_20261124/et/htr1/README.md) trova zero ricevute complete con l’ora di arrivo di tutti gli input. Alcuni passaggi a monte sono conservati. La copia corretta dei prezzi Xetra e il catalogo italiano TR risalgono rispettivamente al 15 novembre e al 3 dicembre 2026, dopo la fine del campione. Rimane possibile una distorsione dovuta alle revisioni e ai titoli sopravvissuti nel catalogo.

[Xetra](https://www.cashmarket.deutsche-boerse.com/cash-en/trading/trading-calendar-and-trading-hours) indica le 9:00 come inizio della seduta principale. L’orario effettivo del primo prezzo del file e la quotazione disponibile su TR restano da documentare. Lo zero vale solo se il piano era completo e trasmissibile prima del prezzo di apertura. Se arriva dopo occorre una quotazione successiva, eventualmente nello stesso giorno. La serie giornaliera non la identifica.

## Decisione di ricerca

Con la sola omissione del rinvio del 4 aprile 2022 e una nuova simulazione di tutti gli ordini successivi, il margine di RQK scende a +538 €, +1.751 € e +3.166 € rispettivamente a due, una e zero sedute. A zero i 22 passano da +4,47% a −3,83%. È una diagnosi di sensibilità, senza eliminare il caso dal test principale. Le bande simultanee includono lo zero in entrambi i perimetri. G6B resta la base e RQK il candidato. Priorità a date nuove, ricevute orarie e verifica dei 47 mesi a parità di regole, con controlli solo K e rinvio spostato. Nessuna promozione operativa.

[Completo](out/completo.csv) · [Media](out/media30.csv) · [Differenze](out/scarti.csv) · [Rinvio](out/aprile.csv) · [Bande](out/bande.csv)
