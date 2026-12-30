# Alfy · ALFY-01J e ALFY-02E EXPERIMENTAL

30 dicembre 2026 · [Piano registrato](https://github.com/AM1975MA/Test/blob/c266d31c9015270537c90d4fc44e5f3fe0990913/research/perseo_20261124/et/alfy/j01/PIANO.md) · [12 confronti](results/Alfy_01J.csv) · [Dati JSON](results/Alfy_01J.json) · [Replica e fonti](REPLICA.md) · [Stato](results/gate01J.json)

**Esito.** In USA a 5 sedute Alfy sostituisce più del doppio dei titoli rispetto al momentum. Nei dati storici il vantaggio lordo è inferiore al costo differenziale stimato. La misura dello spread è però fragile e il risultato netto è compatibile sia con un vantaggio sia con una perdita. Nessuno dei 12 confronti netti dopo il riallineamento supera Holm al 5%. Restano sospesi ALFY-02 ufficiale e ALFY-03. ADV21 sempre almeno un milione di USD negli USA e di EUR in TR ed EU.

## Quanto incide la rotazione

Punti base medi per periodo, senza capitalizzazione. Stesse date per Alfy e momentum a 63 sedute. Selezioni congelate in I, dopo le 17 esclusioni prudenziali statunitensi. RESEARCH, dal primo segnale di fine 2020 ai segnali di settembre e ottobre 2026. La colonna finale include il mantenimento dei titoli comuni con riallineamento al nozionale.

| Universo | H | Date comuni | Titoli cambiati Alfy / mom. | Lordo su mom. | Netto con chiusura totale | Netto con riallineamento |
|---|---:|---:|---:|---:|---:|---:|
| USA | 5 | 284 | 64,2% / 31,1% | +11,62 | +8,62 | **−7,90** |
| TR | 5 | 295 | 78,1% / 29,5% | +17,87 | +22,37 | +2,09 |
| EU | 5 | 295 | 77,0% / 29,7% | +18,42 | +22,71 | +3,07 |
| USA | 21 | 60 | 71,8% / 66,0% | −16,31 | −21,23 | −26,51 |
| TR | 21 | 67 | 73,8% / 58,3% | +14,84 | +14,72 | +10,41 |
| EU | 21 | 67 | 75,8% / 59,4% | +3,70 | +5,27 | −0,94 |

Sui 285 segnali USA settimanali completi per Alfy il costo medio scende da 64,28 pb con compravendita integrale a 41,71 con sole sostituzioni e 45,81 con riallineamento. In quest'ultimo caso il vantaggio sui rendimenti lordi dell'universo passa da +24,65 prima dei costi a −21,16 dopo. Questo margine è distinto sia dal rendimento assoluto sia dal confronto con un altro metodo gravato di costi.

Sulle **284 date comuni**, Alfy sostiene 45,76 pb contro 26,25 del momentum. Il divario si scompone in 16,24 pb di spread sulle quantità movimentate e 3,27 di commissioni. Sottraendoli da +11,62 si ottiene −7,90 pb con t −0,50, intervallo al 95% da −38,88 a +23,08. Alfy vince il 51,4% delle volte. La media è negativa anche con sole sostituzioni, −11,34 pb. [Dettaglio](results/rotation.csv) · [Commissioni e multipli](results/sensitivity.csv)

**Dipendenza dalla stima.** A commissioni invariate il pareggio relativo si ha con circa il 51,4% della componente variabile ipotizzata. Dimezzandola si arriva a +0,22 pb. Se ogni ETF avesse lo stesso spread di 10 pb, lo scarto sarebbe +5,06 pb, a 20 pb +1,77. È una sensibilità aggiunta dopo la prima analisi, senza ricalibrare il modello. Il pareggio riguarda la differenza media con momentum. Non è il moltiplicatore di Sharpe di un portafoglio. [Scenari](results/uncertainty.csv)

## Perché il 2026 USA appare così debole

- Fino al 2025, su 245 settimane appaiate, il vantaggio lordo è +15,53 pb e il netto con riallineamento −1,41. Nel 2026 parziale, su 39 date, il lordo è già −12,95. La rotazione sale al 69,0% contro il 25,5% del momentum. I costi diventano 67,49 contro 31,81 e ampliano lo scarto a **−48,63 pb**, t −0,78. Intervallo da −174,82 a +77,56.
- Con la stessa contabilità, sulle 23 settimane già coperte lo scarto netto è −166,25 pb. Nelle altre 16 è +120,45. Prima dei costi erano −131,56 e +157,55. La vecchia copertura selezionava periodi molto diversi. Non è dimostrato un effetto causale dei dividendi sui rendimenti. [Finestre](results/recovery.csv)
- Le posizioni relative nei gruppi oro e semiconduttori contribuiscono per −23,60 e −21,48 pb al differenziale netto del 2026. Materiali contribuisce per +14,35. Sono contributi contabili su rendimenti relativi alla media di ciascuna data, con classificazioni indicative. [Attribuzione](results/themes.csv)
- Nell'intero campione il differenziale è +9,17 sulle 143 date prive di avvisi di identità, fonte o detenzione sui due panieri e −25,21 sulle altre 141. Alcuni avvisi si conoscono solo dopo il segnale. Escludere quelle settimane in produzione introdurrebbe una selezione retrospettiva. Anche STRESS settimanale USA, definito prima degli esiti, cambia segno a +6,85 pb e resta inconcludente.

## Dove si concentra la prevedibilità

Rank IC USA a 5 sedute +0,03988 su 290 date, t 2,95. La componente tra gruppi è +0,03491, quella interna +0,00497. La prima rappresenta l'87,5% della media totale. La differenza fra componenti ha p corretto 0,081 in RESEARCH e 0,016 in STRESS. La componente interna ha p nominale 0,034 e corretto 0,406 in RESEARCH. **Nessuna delle 12 componenti interne supera la correzione.**

In media il 18,9% degli strumenti è isolato. Con uguale peso ai gruppi di almeno tre strumenti, l'IC medio interno è +0,0222 e quello fra medie +0,0262. Queste due correlazioni hanno denominatori diversi e non vanno sommate. Nella Top 10 il 69,9% delle posizioni ha almeno un confronto esterno alla selezione nello stesso gruppo. Il vantaggio medio contro tali pari è +10,44 pb lordi, p corretto 1,00. L'evidenza sulla scelta di singoli ETF resta debole. [Decomposizioni](results/clusters.csv)

## Quotazioni osservate e qualità dei dati

Valori in pb. Per ogni ETF si prende la mediana delle rilevazioni valide, poi si calcola la mediana fra gli ETF abbinati. Riferimento Top 10 a 5 sedute RESEARCH. Il segnale USA è del 25 giugno, quelli europei del 21 ottobre 2026.

| Universo e sede | Date | ETF coperti | Stima OHLC | Denaro-lettera osservato |
|---|---|---:|---:|---:|
| USA Arca intraday | 1–2 luglio | 0/10 | — | — |
| USA NYSE Texas intraday | 1–2 luglio | 4/10 | 263,62 | 52,84 |
| USA Arca chiusura | 1–2 luglio | 8/10 | 237,17 | 47,77 |
| EU Xetra ordinario | 29–30 dicembre | 10/10 | 0,00 | 13,79 |
| TR ricostruito su Xetra ordinario | 29–30 dicembre | 10/10 | 0,00 | 11,20 |

Fra tutti i 369 ETF USA ammessi, le coperture sono rispettivamente 43, 232 e 238. La correlazione di rango tra stima e spread alla chiusura di Arca è 0,244. Sui 140 ETF EU abbinati su 141 ammessi a Xetra ordinario la mediana osservata è 7,53 pb, contro zero nella stima storica. L'intervallo europeo è 69–70 giorni dopo il segnale. Le quotazioni locali non documentano il costo all'apertura, la migliore quotazione nazionale USA o l'esecuzione di Trade Republic. Nessuna osservazione è usata per correggere segnali o spese storiche. [Sedi e fasce](results/quotes.csv) · [Copertura](results/quote_audit.csv)

**Rettifiche successive.** Tra 369 ETF USA per due giorni, confrontando prezzo medio consolidato e chiusura del pannello, ITA e QUAL differiscono di oltre il 20%. I frazionamenti di novembre documentati dagli emittenti sono 3 a 1 e 4 a 1. I volumi storici scalano in modo inverso. Per entrambi gli strumenti e i due giorni il controvalore differisce di meno dello 0,4% dal consolidato. Dopo normalizzazione solo di controllo resta una rilevazione di Arca fuori dall'intervallo giornaliero con tolleranza 0,5%, KCE alle 09:31 del primo luglio. Il punto medio del book può differire dai prezzi scambiati. Nessuna sovrascrittura. [Confronto](results/basis.csv)

**Distribuzioni.** Preservate 376.696 righe, comprese repliche fra orizzonti e filtri. Recuperate 113.379 stime precedentemente mancanti, tutte in finestre con stacco registrato. Le 21 coppie valide richiedono al massimo 27 sedute. Le stime presenti sono invariate. Lo zero della formula non garantisce uno spread nullo. Restano 1.556 rendimenti mancanti, incluse le sovrapposizioni, e 929 righe USA con identificazione storica incerta. In USA a 5 sedute RESEARCH rimangono 683 rendimenti mancanti su 116.163 righe, sette nella Top 10 su 292 segnali programmati. [Copertura](results/coverage.csv)

**Controllo sul rumore.** Dopo i 20 test di I, su 100 repliche tre p nominali sotto 0,05 a 21 sedute, incluso IC 0,0484. Nessuno supera Holm. Dopo la pausa e il [protocollo di conferma](CONTROLLO.md), il controllo disgiunto su 1.000 repliche per orizzonte non conferma gli allarmi. A 5 e 21 sedute p dell'IC 0,891 e 0,493, dello Sharpe lordo 0,787 e 0,775. Verificati indici, shock sul futuro e controllo positivo. Si testa il meccanismo temporale su segnali sintetici. Restano i rischi nella fonte storica. [Iniziale](results/random.csv) · [Conferma](results/confirmation.csv)

**Decisione.** Storico già ispezionato, nessuna nuova conferma indipendente. TR è una ricostruzione dalla base europea. Restano non certificati i dodici controlli su versioni disponibili al momento della decisione, uscite e appartenenza, distribuzioni e basi degli split. Prossimo test proposto su un periodo nuovo, con acquisizione simultanea delle quotazioni all'orario di entrata e uscita per entrambe le selezioni, più riconciliazione delle identità. Conservare il modello congelato e separare l'ipotesi di selezione dei gruppi da quella di scelta dei singoli ETF.
