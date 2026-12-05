# Perseo U101 · La traiettoria del cluster come conferma del ticker

La scelta precede la conferma. Una volta fissati i ticker e i pesi con i soli segnali individuali U100, si guarda come stanno andando gli altri ETF dello stesso gruppo. Nel test 2024–2026 dimezzare il peso in presenza di un gruppo debole riduce il drawdown e il CAGR di tutti e tre i panieri. A parità di esposizione il filtro non migliora il rendimento netto su nessun paniere nella prova in cui il ticker viene scelto per primo.

## Le due liste

- **Ticker prima.** Ogni mese si seleziona il migliore decile dei punteggi individuali U100 nell'intero paniere, arrotondato per eccesso. Si assegnano pesi uguali e si risolvono i pareggi per ticker. Il punteggio include la volatilità neutralizzata rispetto al momentum definita in U100. Le famiglie sono deduplicate. L'appartenenza a un cluster interviene dopo la scelta e più ticker dello stesso gruppo possono figurare nella lista. Questa prova aggiuntiva è stata specificata dopo aver osservato la copertura ridotta della prova sugli ordini U100.
- **Ordini U100 congelati.** Si riproducono gli ordini individuali neutra/libera di U100. In quella lista U100 aveva già utilizzato i cluster per diversificare e trattenuto un rappresentante per gruppo. Si testa il solo effetto di aggiungere una conferma alle decisioni effettivamente archiviate. Il conto senza filtro coincide con il NAV U100 per ogni giorno.

Per ciascuna lista e variante rimangono identici i ticker candidati prima della decisione sul peso. Un taglio lascia il suo importo in liquidità. Nessun altro strumento prende il posto del candidato. Le due liste hanno universi di scelta differenti e livelli di rendimento differenti. I confronti sull'efficacia sono tutti interni a ciascuna lista.

## Conferma disponibile alla data

Per ogni ticker leggo i suoi compagni nello snapshot mensile storico U94. Escludo la sua intera famiglia. Ogni altra famiglia deve avere 22 chiusure consecutive fino al giorno precedente l'ordine. Se sono disponibili almeno due altre famiglie, la mediana dei loro rendimenti logaritmici nelle ultime 21 sedute determina il segno del cluster. Un segno positivo conferma una scelta long. Un segno nullo o negativo la contraddice. Se mancano osservazioni, si conserva il peso individuale. Nessuna quotazione futura determina l'ammissibilità.

La prova principale dimezza il peso in caso di segnale contrario. Ho verificato tre varianti. Il **veto** azzera quel peso. La **conferma su due tratti** distingue le prime 16 sedute dalle ultime 5, assegna il 100% del peso con entrambi i tratti positivi, il 75% con segni misti e il 50% con entrambi non positivi. La regola **solo all'ingresso** aspetta la prima conferma disponibile per ammettere un nuovo candidato con gruppo contrario. Lo ricontrolla alla decisione mensile successiva solo se è ancora nella lista individuale. Dopo l'ammissione valgono le normali decisioni sul ticker. Si tratta di ammissione al segnale e l'apertura può comunque mancare.

Il controllo **pari esposizione** mantiene esattamente lo stesso capitale-obiettivo investito alla data del filtro principale. Fra i candidati con dati di gruppo sufficienti applica la stessa riduzione proporzionale a tutti. Mantiene il peso degli altri. Un controllo equivalente isola la scelta delle nuove ammissioni. Le tabelle comprendono anche due confronti che richiedono un trend positivo del ticker stesso o del resto del mercato esterno al suo cluster.

## Risultato quando il cluster interviene solo dopo la scelta

34 mesi di verifica dal 2 gennaio 2024 al 2 novembre 2026. CAGR annualizzato netto, commissione 15 punti base per lato, osservazione dei segnali alla chiusura precedente, esecuzione all'apertura. La liquidità rende zero.

| Misura | Europa | USA | Trade Republic |
|---|---:|---:|---:|
| CAGR del solo segnale individuale | 9,39% | 18,17% | 11,44% |
| CAGR con peso dimezzato su segnale contrario | 7,52% | 16,53% | 10,91% |
| CAGR con riduzione uniforme a pari esposizione | 7,69% | 16,61% | 10,95% |
| CAGR con veto | 5,63% | 14,80% | 10,28% |
| CAGR con due tratti | 8,09% | 16,33% | 9,61% |
| CAGR aspettando la conferma solo all'ingresso | 5,94% | 13,90% | 9,86% |
| Drawdown massimo del solo segnale individuale | −15,16% | −17,43% | −20,54% |
| Drawdown massimo con peso dimezzato | −11,60% | −15,40% | −16,64% |
| Drawdown massimo del controllo a pari esposizione | −11,60% | −15,40% | −17,11% |

Il contributo medio netto del dimezzamento rispetto alla stessa esposizione è −1,37 punti base al mese in Europa (intervallo da −4,99 a +2,04), −0,56 negli USA (da −3,75 a +2,46) e −0,08 su TR (da −6,49 a +5,66). Gli intervalli al 95% comprendono zero. In Europa e negli USA la riduzione uniforme dell'esposizione riproduce il drawdown del filtro alla precisione mostrata. Su TR la selezione mirata contiene il massimo drawdown di ulteriori 0,47 punti percentuali su questa finestra. Per il periodo completo di 82 mesi, gennaio 2020–novembre 2026, i CAGR individuale e con dimezzamento sono rispettivamente 4,66% e 2,28% EU, 10,74% e 8,21% USA, 6,24% e 5,98% TR.

### Che cosa è successo ai ticker contrari

| Episodi candidato–mese, 2024–2026 | Europa | USA | TR |
|---|---:|---:|---:|
| Candidati con direzione del gruppo disponibile / totale | 169 / 378 | 154 / 272 | 2.264 / 3.199 |
| Con gruppo contrario | 67 | 34 | 351 |
| Positivi nel mese successivo fra i contrari | 51 | 21 | 227 |
| Negativi fra i contrari | 16 | 13 | 123 |
| Invariati fra i contrari | 0 | 0 | 1 |

Il veto europeo avrebbe evitato 16 perdite e rinunciato a 51 rialzi. Nei pesi originali sull'intero portafoglio questi episodi valgono in media **13,38 punti base lordi di perdite evitate e 46,65 punti base di rialzi persi al mese**. Negli USA i valori corrispondenti sono 19,95 e 46,15, su TR 20,03 e 31,53. Questo conteggio considera il rendimento di ogni posizione fra due aperture e i pesi-obiettivo originari. Il risultato economico netto usa un conto separato con costi, liquidità, posizioni pregresse e aperture mancanti.

Il confronto fra confermati e contrari nello stesso mese è disponibile in 17 mesi EU, 7 USA e 28 TR. La differenza osservata fra i rendimenti medi dei due gruppi, a pari peso per mese, è −0,38 punti percentuali EU, −0,37 USA e +0,24 TR. Tutti gli intervalli includono zero. Gli episodi che condividono mese o cluster possono condividere anche lo stesso andamento. Per gli intervalli si ricampionano mesi appaiati in blocchi di tre, con 5.000 repliche. Nella verifica TR nove esiti di candidati erano privi del rendimento apertura–apertura; nessuno dei nove era classificato contrario. [Conteggi e contributi](risultati/ticker/diagnosi.csv) · [Confronti entro lo stesso mese](risultati/ticker/date_appaiate.csv)

## Controllo sugli ordini U100 effettivi

La conferma era valutabile per 38 su 278 candidati EU, 46 su 237 USA e 663 su 1.954 TR. Il CAGR netto individuale e con dimezzamento è stato rispettivamente 10,80% e 10,45% EU, 17,16% e 16,50% USA, 12,93% e 12,67% TR. Il contributo medio contro pari esposizione è −1,46 punti base al mese EU, −1,26 USA e +0,57 TR. Su TR l'intervallo comprende zero. Questa prova preserva gli ordini già studiati, con meno confronti disponibili rispetto alla lista scelta direttamente per ticker. [Conto U100 e varianti](risultati/u100/performance.csv) · [Intervalli appaiati](risultati/u100/confronti.csv)

## Interpretazione e riproduzione

Per la finestra verificata la conferma di trend a 21 sedute non supera il criterio di promozione. Durante la verifica una riduzione dell'esposizione ha attenuato la perdita massima. Per promuovere la scelta dei singoli ticker serviva però un vantaggio anche rispetto alla stessa quantità di liquidità. Il test esamina decisioni long mensili, un particolare orizzonte e gruppi definiti dalla correlazione storica. I periodi erano già stati utilizzati dal progetto e il confronto è retrospettivo.

Per ogni data gli archivi dei segnali riportano le altre famiglie attraverso i loro ticker rappresentativi, l'ultima chiusura conosciuta, il numero di compagni, le tre misure di traiettoria, lo stato della conferma e ogni peso-obiettivo. Gli archivi esiti sono distinti dai segnali. Il conto tratta le aperture mancanti come U100. Il controllo con barre fisicamente troncate al 30 giugno 2025 riproduce segnali, pesi, esiti maturi e NAV anteriori alla rispettiva chiusura del conto corto. La lista ticker-prima viene ricostruita indipendentemente usando solo data, ticker e punteggio per verificarne l'indipendenza dal cluster in fase di scelta.

[Protocollo](PROTOCOLLO.md) · [Solo nuovi ingressi](INGRESSO.md) · [Specifica ticker-prima](TICKER_PRIMA.md) · [Risultati e drawdown](risultati/ticker/performance.csv) · [Risultati per anno e intervalli](risultati/ticker/confronti.csv) · [Verifiche](risultati/ticker/verifiche.csv)

Dalla radice del repository, con le barre U92 e le dipendenze Python di U100, eseguire il comando seguente. Il programma rigenera anche i candidati U100 sullo storico corto prima di confrontare le previsioni.

```bash
bash research/perseo_20261124/u101/riproduci.sh "$CACHE" "$WORK"
```
