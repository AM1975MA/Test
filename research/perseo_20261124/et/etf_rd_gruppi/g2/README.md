# ETF-RD-G2 · Quando conviene lasciare un ETF

31 dicembre 2026 · [Piano fissato prima dei calcoli](https://github.com/AM1975MA/Test/blob/11dbd085e30722a9ff584aa0ded600c9153fdefd/research/perseo_20261124/et/etf_rd_gruppi/g2/PIANO.md) · [G1](../g1/README.md) · [Codice](run.sh)

**Decisione.** Conservare l’errore di replica come misura di qualità dell’ETF scelto per un gruppo. Fermare questa proposta di rotazione. Il modello prevede male la convenienza di lasciare la posizione. Le istruzioni e i conti già congelati rimangono invariati. Qui si misurano cambi ipotetici su cinque sedute con lo stesso punto di partenza. Ogni data riparte da zero.

## 1 · Da dove arriva il risultato nei 22 mesi ordinari

Per ogni data TR si prende la maggiore posizione attiva, escluso l’indice, nel conto simulato F13 Z c1 alla vigilia. Si tiene fissa per il confronto e si prova a sostituirla con D, l’ETF vicino al centro del gruppo G1 con un filtro di liquidità. Si usano le quantità effettive della simulazione e il capitale della vigilia. Ogni voce è una **media in punti base del conto per occasione**, incluse le mancate esecuzioni a zero. La vendita confronta cassa infruttifera e mantenimento, l’acquisto misura il beneficio ulteriore della destinazione. Entrambi includono la propria commissione. Le due voci usano le medesime coppie eseguibili.

| Periodo del piano | Date | Cambi c1 | Vendita c1 | Acquisto c1 | Netto c1 | Netto c2 |
|---|---:|---:|---:|---:|---:|---:|
| Tutte le date | 278 | 104 | −5,76 | −5,34 | −11,10 | −17,61 |
| 2022–24 | 153 | 60 | +7,53 | −8,94 | −1,41 | −9,26 |
| 22 ordinari | 94 | 40 | +24,05 | −11,34 | +12,71 | +3,64 |
| Mesi forti coperti | 46 | 11 | −48,37 | +14,05 | −34,31 | −51,22 |

Origini TR dal 14 maggio 2021 al 19 ottobre 2026. Due date senza posizione mappabile sono lasciate a zero. Le 46 nei mesi forti coprono 11 mesi su 13. Il conto completo dal 2 gennaio 2020 al 2 novembre 2026 resta il riferimento per tutti gli 82 mesi. I mesi forti sono definiti a posteriori dal rendimento mensile di H almeno pari al 10%. I 22 ordinari vanno da gennaio 2022 a novembre 2023 escluso luglio 2022. Le etichette dipendono dalla data del piano, anche se la fine cade nel mese successivo. Non entrano nei modelli.

- **La stagnazione ha fasi diverse.** A una e due sedute il 2022 dà +59,48 e +26,48 pb, il 2023 −39,58 e −16,56, il 2024 −24,14 e −37,68. Anche il 2025 e la porzione del 2026 danno entrambi i segni negativi. Prima del 2024 in aggregato +6,40 e +2,23, dal 2024 −27,63 e −36,33.
- **Dipendenza dai casi migliori.** Nei 22 ordinari, togliendo i tre maggiori benefici, la media diventa −16,25 e −8,42 pb. La banda simultanea esplorativa a una seduta va da −36,34 a +61,77, quella sul periodo intero da −44,14 a +21,93. Non si può attribuire al cambio un miglioramento stabile. La differenza sui soli casi in cui Z possiede ancora l’intera quantità prima dell’esecuzione, ponendo a zero gli altri, è +9,94 e −3,60 pb nei 22 mesi.
- **Quanto spostare.** Con un quarto, metà o tutto il quantitativo iniziale, sull’intera storia a una seduta si ottengono rispettivamente −9,25, −14,42 e −11,10 pb, nei 22 mesi +1,83, +5,38 e +12,71. Nei mesi forti −38,99, −59,78 e −34,31. Cambiano anche le occasioni eseguibili. Con il 25% passano 26 cambi su 46 nei mesi forti, col 100% ne passano 11. Ridurre la taglia può far uscire più spesso.
- **Rischio comparabile.** Per ciascuna coppia eseguibile si riduce il lato con maggiore volatilità monetaria stimata dai 60 rendimenti passati. Sulle 104 coppie c1, 102 permettono l’abbinamento con quote intere, scarto mediano dello 0,13% dal rischio obiettivo fra le due gambe. Il contributo della scelta a rischio iniziale allineato, sul totale delle occasioni, è −5,13 pb c1 e −8,49 c2. Nei 22 ordinari +7,44 e −2,87. Le parti residue misurano riduzione dell’esposizione, eventuale nuova esposizione oltre la quota abbinata e casi indivisibili. La volatilità qui riguarda la singola posizione.
- **Uscire senza riacquistare.** Liberando il vincolo di acquisto cambiano i casi. La vendita integrale senza rientro sulle proposte D passa da 104 a 138 eseguiti c1, vale −17,27 pb sul periodo intero, +15,56 nei 22 ordinari e −88,66 nei forti. Col filtro di beneficio netto, la sola vendita dà +1,89 e +2,19 sull’intero, che scendono a −6,46 e −5,65 togliendo i tre migliori casi. È una prova favorevole alla cassa, perché manca il costo di rientro.

[Vendita e acquisto](alternativa.csv) · [Bande](alternativa_bande.csv) · [Taglie](taglie.csv) · [Cassa](cassa.csv) · [Capienza](capienza.csv). La divisione in due gambe, la cassa separata, i tagli parziali e il confronto di volatilità monetaria sono approfondimenti esplorativi successivi alla prima lettura.

## 2 · Quanto migliora il rappresentante

Il titolare G1 è il rappresentante più liquido del gruppo che guidava il momentum a 60 sedute alla decisione precedente, con le stesse regole di ripiego di G1. G sceglie la destinazione dalla previsione G1 completa già calcolata in ordine cronologico. L è la linea più liquida. C minimizza la media degli scarti giornalieri quadratici rispetto alle altre famiglie del gruppo per 60 giorni prima degli ultimi cinque. D applica lo stesso criterio alla metà più liquida per controvalore medio dei 20 giorni precedenti gli ultimi cinque, con valore della quota entro 9.500 e volume mediano precedente per prezzo almeno 95.000, ripiegando su L se necessario. La famiglia è sempre rappresentata dalla linea G1 fissata alla data del piano.

| Area | Casi comuni | Errore L | Errore C | Errore D | Netto D c1 | c2 | s1 | s2 | Metà positive c1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| TR | 221 | 118,28 | 67,60 | 77,88 | −10,11 | −7,65 | −2,18 | −13,66 | 5/30 |
| USA | 193 | 159,66 | 99,16 | 95,45 | +2,67 | +8,64 | −16,10 | −8,69 | 12/30 |
| EU | 188 | 76,91 | 52,89 | 51,03 | +9,29 | −10,85 | −3,11 | +0,47 | 9/30 |

Errore assoluto medio in pb a cinque sedute, ingresso c1, escludendo dal gruppo la famiglia della linea in esame. Casi valutabili comuni a L, C, D e ai due ritardi. I netti si riferiscono invece a tutte le 278, 259 e 256 origini rispettivamente. In questa tabella si usano 10.000 unità convenzionali e fino a 9.500 impegnate, come in G1. Nessuna somma fra valute.

La riduzione di errore C contro L a una seduta è di 50,68 pb in TR, banda simultanea da 20,73 a 80,62. C e D migliorano la fedeltà in tutte le 90 metà. In TR, C permette 116 cambi contro 175 di L e 171 di D. Si passa da −20,85 pb di L a −2,04 di C. La differenza C meno L ha banda da −10,24 a +47,86. Su ciascuna area 15 coppie complementari producono 30 metà dipendenti. Il controllo esplorativo per correlazione massima col resto del gruppo ottiene 92,32 pb di errore in TR, la volatilità minima 141,84 e quella mediana 119,80. La superiorità di C sulla sola correlazione resta incerta.

[Errori](fedelta.csv) · [Controlli semplici su date comuni a sei metodi](riferimenti.csv) · [Economia](economia.csv) · [Metà](meta.csv) · [Intervalli](intervalli.csv) · [Copertura](copertura.csv). BL e BD impiegano il punteggio B di G1 con L o D. Z nella tabella economica usa la stessa base di 10.000 sul maggiore ETF di Z. Le quantità proprie del conto sono separate nel primo paragrafo.

## 3 · Il modello sa quando uscire

Le quattro risposte sono la media dei gruppi meno il rendimento del titolare e il rendimento della destinazione meno tale media, entrambe mediate sui due ritardi, oltre al beneficio netto del cambio c1 e c2. Le prime due hanno costi esclusi. Le ultime due includono i vincoli. Se il gruppo è invariato, si tiene il titolare. Esposizioni, volatilità, rendimenti recenti, distanza dall’indice, punteggi G1 e volumi storici sono disponibili alla vigilia. Il modello diretto usa anche la variabilità relativa dei due strumenti. Le stime Ridge crescono nel tempo. Servono almeno 13 osservazioni mature di stima e 13 di convalida interna con cinque sedute di separazione dall’ultimo esito a due giorni di ritardo. Penalità 0,1, 1 e 10, selezionate per errore quadratico. Si riaddestra ogni 13 origini, anticipando il primo riesame esterno alla maturazione delle prime 13 convalide. Prima di quel momento si mantiene.

Su 166 proposte confrontabili della maggiore posizione Z a importo uniforme, la previsione di uscita peggiora lo scarto quadratico rispetto alla media passata dello 0,76%, la destinazione del 4,67%. Il netto migliora dello 0,41% e 1,47%. La stima del beneficio netto positivo a entrambi i ritardi riduce i cambi da 97 a 34 nelle 247 date coperte e già stimabili c1, da −31,73 a −0,42 pb per data. A due sedute il filtro dà −3,16 pb. Nei mesi forti il saldo positivo c1 su importo uniforme dipende da un solo eseguito. Con le quantità proprie di Z il filtro comporta 41 e 38 cambi, impatto −1,63 e −0,81 pb sul capitale per data, −0,67 e −0,79 nei 22 ordinari. Nessuna regola supera tutti i criteri del piano.

[Stime per proposta](stime.csv) · [Confronti dopo l’avvio](estremi.csv). «Uscita» richiede segno positivo del primo contributo, «doppia» anche del secondo, «saldo» il netto positivo a entrambi i ritardi e «media» lo stesso test sulle medie storiche. Le prove a rischio o quantità diverse conservano ipotesi e denominatori distinti.

## 4 · Covarianza e fattibilità

Confronto fra due combinazioni metà ETF e metà indice. Si stima la differenza di varianza giornaliera dai 60 rendimenti logaritmici precedenti con o senza la covarianza diretta e si misura l’esito su 21 sedute da h+1. Su 218 cambi proposti TR con copertura, il segno corretto passa dal 79,8% all’84,4% ma l’errore assoluto medio sale da 6.129 a 6.986 pb². L’incremento di 4,59 punti ha p simultaneo 0,060. Sul titolare Z si passa da 78,9% a 81,1%, p 0,536. La covarianza migliora il segno in 19 metà TR, l’entità in una. G1 confrontava i ranghi di tutte le coppie. Qui si giudica la variazione su una specifica alternativa. [Rischio](rischio.csv)

Il controllo F13 Z c1 trova 1.082 movimenti in 1.077 combinazioni data-strumento, senza buchi di barra, date anteriori alla quotazione dichiarata o superamenti della soglia simulata del 10%. In 529 casi il quantitativo supera l’1% del minore fra volume giornaliero e mediana precedente. Nei 13 mesi forti le tre linee con maggiore contributo attivo spiegano il 41,75% della somma dei contributi logaritmici positivi delle linee attive, indice escluso. Sette delle loro 21 combinazioni data-strumento superano l’1%. Per D a quantità di Z c1, 20 delle 187 proposte riguardano quantità già ridotte nel percorso originale prima dell’apertura simulata, otto tra le 104 completate. Questi sono controfattuali a posizione congelata. [Verifica storica](disponibilita.csv)

Rimangono ignoti l’effettiva disponibilità del catalogo per data, revisioni e abbinamenti storici, prezzi denaro e lettera, profondità e quantità all’asta del broker. I volumi sono un’approssimazione della capienza e non identificano flussi netti fra gruppi. Vedi [Vanguard, liquidità degli ETF](https://www.it.vanguard/content/dam/intl/europe/documents/delete/etf-perspectives-en.pdf#page=5) e [ICI, capitolo 4](https://www.ici.org/system/files/2025-05/2025-factbook.pdf#page=67).

## 5 · Replica

Rieseguiti su TR integrale F07, apprendimento F08 da serie congelate con controllo F02, F09, F10, stime mensili e settimanali F11, stime F12 e segnali F13, inclusi T, F e Z. Il confronto con gli archivi dà 696 percorsi e 696 registri di movimenti, comprese durate e regole differenti, 202 matrici di piani e 69 matrici di stime senza differenze nei byte dei valori. Si parte ancora dagli input congelati F06, dalle distanze W31, dai cataloghi e dai pannelli storici indicati in G1. È una replica numerica condizionata a tali fonti. [Riscontro](monte.csv)

Per ripetere usare le cartelle g1 e g2 nella stessa radice privata e gli archivi G1 più Perseo_F02.zip. Eseguire prima `bash g1/run.sh /percorso/archivi`, poi `bash g2/run.sh /percorso/archivi`. Valgono ambiente e versioni G1. Si controllano anche 1.704 righe di confronto G1, prefissi temporali, shock sui dati futuri, additività e valori iniziali. Le etichette di gruppo e le classi di rendimento ex post restano separate. I CSV analitici più grandi e le matrici individuali sono nell’archivio privato di progetto.

Le regole economiche seguono [G1](../g1/ECONOMIA.md). Ritardo di una o due sedute. Ogni lato costa 1 più 15 pb con capienza del 10% in c1/c2, 1 più 30 pb con capienza dell’1% in s1/s2. Il volume della giornata è un controllo simulato successivo al piano. Le due gambe sono simultanee e indivisibili, l’acquisto ammette un’apertura entro il 2% sopra la chiusura precedente. La valutazione finale include gli stacchi disponibili e nessuna liquidazione. Non si replicano nella singola coppia gli stop e i rinvii del conto. Nessuna imposta. Le bande usano 4.999 ricampionamenti circolari di 13 origini col massimo scarto standardizzato per famiglia, periodo, mercato e titolare. Sui sottoinsiemi i blocchi scorrono sulle sole date selezionate. Molte ipotesi precedenti hanno già usato questa storia. Mancano osservazioni indipendenti.

**Prossimo controllo utile.** Prima di riaprire la selezione, ottenere riscontri datati sulla disponibilità e sull’esecuzione delle esposizioni determinanti. Valutare separatamente il costo di perdere il rialzo del titolare, il costo di rientro e un’alternativa a rischio comparabile su date nuove, lasciando immutati i confronti prospettici già registrati.
