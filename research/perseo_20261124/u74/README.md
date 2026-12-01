# U44 · Protezione dalla concentrazione dei due ETF

**Su Trade Republic, dimezzare il capitale investito quando i due ETF di U44 si muovono quasi insieme migliora il test storico. Su USA ed Europa costa rendimento. Manteniamo U44 come strategia comune.** Il ranking, i ticker, gli stop e i rientri restano quelli del riferimento U44. La variante interviene sulla quantità di capitale investita.

[Rapporto in PDF](Rapporto_U44_protezione_TR.pdf) · [Risultati completi](COPPIA_SINTESI.csv) · [Rotazioni e segnali disponibili prima dell’apertura](COPPIA_SEGNALI.csv) · [Confronto per mese](COPPIA_MESI.csv).

## Da dove nasce la perdita TR

Il conto U44 registra il massimo locale il 28 agosto 2026 e il minimo il 6 novembre. In settembre compra Global Mining e Silver Miners. Le perdite lorde, misurate dalle aperture di acquisto e vendita, sono rispettivamente 8,13% e 8,73%. In ottobre compra Solar Energy e Global Clean Energy Transition. Perdono 8,04% e 8,69%. In ciascuno dei due cicli non ci sono altri ordini tra acquisto e vendita. Gli stop registrati nelle 98 sedute da luglio al 13 novembre sono del 2 luglio e del 5 novembre. [Ordini U44](../u59/results/ORDINI.csv) · [Attribuzione per ETF](POSIZIONI_TR.csv).

Già all’apertura di settembre la correlazione dei due ETF, misurata sui rendimenti delle 63 sedute precedenti, era 0,94. Per la coppia di ottobre era 0,89. Il segnale misurava la concentrazione del rischio e poteva presentarsi anche prima di un rialzo. A settembre 2025, per esempio, il ciclo TR cresce del 16,17% con U44 e dell’8,00% con la regola. [Correlazioni ricostruite sui prezzi Xetra](TR_CORRELAZIONI.csv).

## Le due regole provate

1. **Protezione settimanale sul patrimonio.** Alla prima apertura della settimana dimezzare l’esposizione se l’ultima apertura nota di U44 è almeno l’8% sotto il massimo delle ultime 63 sedute e sotto la media a 20 sedute. Ripristinare l’esposizione quando torna sopra la media. La regola attenua la fase recente TR. Sull’intero periodo i CAGR USA, Europa e TR scendono rispettivamente a 37,28%, 22,92% e 21,02%. Su TR peggiora anche il drawdown storico, fino a −27,64%. Dei 23 periodi di difesa TR, 18 hanno un saldo peggiore di U44. [Protocollo iniziale](PROTOCOLLO.md) · [Risultati](SINTESI.csv) · [Episodi](EPISODI.csv).
2. **Protezione alla rotazione mensile sulla coppia.** Con due ETF ammissibili e identificabili calcolare la correlazione dei rendimenti giornalieri locali alla chiusura nelle ultime 63 sedute. Servono almeno 50 rendimenti appaiati, con una chiusura osservata in due sedute consecutive per ciascun ETF. Se la correlazione è almeno 0,80, investire metà capitale e tenere il resto in liquidità. In ogni altro caso investire normalmente. Controllare nuovamente alla rotazione successiva e spostare capitale solo al cambio di stato. Tra un cambio e l’altro le quote restano fisse e il peso può allontanarsi dal 50%. [Protocollo della coppia](PROTOCOLLO_COPPIA.md).

Per ciascuna regola il protocollo è stato salvato in un commit precedente ai risultati. Il calo TR è servito a formulare entrambe le ipotesi e le due correlazioni recenti erano già note prima del secondo test. L’intero esercizio è retrospettivo.

## Periodo completo, 2 gennaio 2020 – 13 novembre 2026

Il 13 novembre è l’ultima apertura disponibile per tutti e tre i panieri U44. Ogni confronto impiega le stesse sedute locali del suo riferimento. Il capitale iniziale è 10.000. La liquidità separata rende zero. Il MaxDD è misurato da massimo a minimo sulle aperture giornaliere.

| Paniere | CAGR U44 | CAGR regola coppia | MaxDD U44 | MaxDD regola coppia |
| --- | ---: | ---: | ---: | ---: |
| USA · 149 | 44,95% | 39,39% | −22,35% | −22,35% |
| Europa · 165 | 25,34% | 23,72% | −25,64% | −24,71% |
| Trade Republic · 1.846 | 24,85% | 28,52% | −26,95% | −21,55% |

Nei precedenti **82 cicli completi fino al 2 novembre**, i CAGR U44 e regola sono rispettivamente 45,16% e 39,58% negli USA, 25,46% e 23,84% in Europa, 24,90% e 28,59% su TR. I drawdown completi sono identici a quelli della tabella. Dal 2020 al 1º luglio 2026, prima dell’episodio che ha motivato il test, il CAGR TR sale da 28,71% a 30,81%.

Su 83 rotazioni, compresa quella parziale di novembre, risultano disponibili coppia e correlazione in 76 mesi USA, 51 Europa e 61 TR. La soglia interviene in 18, 14 e 16 mesi. Su TR, 19 mesi hanno un piano senza due slot identificati come ammissibili e 3 hanno prezzi insufficienti. Tutti i mesi restano nel conto. I 16 mesi protetti di TR fanno parte di **8 episodi distinti**, di cui 6 favorevoli e 2 sfavorevoli. Il guadagno di CAGR TR sui 82 cicli è di 3,70 punti, con intervallo descrittivo al 95% da −1,70 a +8,51 punti (10.000 ricampionamenti appaiati di mesi in blocchi da sei). Il risultato lascia aperta anche la possibilità di un vantaggio nullo. [Episodi](COPPIA_EPISODI.csv) · [Intervalli](COPPIA_INCERTEZZA.csv).

Alle soglie 0,70 e 0,90, il differenziale di CAGR TR sull’intero periodo è rispettivamente +4,14 e +1,10 punti. Con 30 punti base per lato, quattro ticket aggiuntivi stimati al cambio di stato e il riferimento U44 anch’esso a 30 punti base, il vantaggio è +3,76 punti. Ritardando di una seduta il cambio di esposizione è +4,64 punti nello scenario a 15 punti base. Il CAGR USA peggiora in tutte le sensibilità. Il controllo a esposizione media simile ribilanciata mensilmente (quota calcolata a posteriori) rende il 22,30% annuo su TR, contro il 28,52% della regola sulla coppia.

## TR dal 1º luglio al 13 novembre 2026

| Metodo | Rendimento cumulato | Calo massimo |
| --- | ---: | ---: |
| U44 ricostruita dagli ordini | −10,91% | −21,92% |
| Protezione settimanale, conto aggregato | −9,01% | −16,32% |
| Protezione settimanale, ordini ETF | −8,89% | −16,33% |
| Protezione della coppia, conto aggregato | −2,20% | −14,29% |
| Protezione della coppia, ordini ETF | **−2,05%** | **−14,16%** |

La regola sulla coppia lascia il capitale interamente investito nei cicli di luglio e agosto. Il conto aggregato mantiene il +13,54% di agosto, passa da −8,71% a −4,43% in settembre e da −8,65% a −4,13% in ottobre. Torna a piena esposizione all’apertura del 2 novembre. Il confronto a ordini usa i prezzi storici Xetra, il costo effettivo simulato di 15 punti base più un euro per ogni ordine e i due prezzi di stop U44. Il patrimonio U44 replica tutte le 98 aperture originali entro 0,000002 euro. [Verifica sui singoli ETF](COPPIA_TR_VERIFICA_ETF.csv) · [Ordini ricostruiti](COPPIA_TR_ORDINI_VERIFICATI.csv) · [Sintesi del riscontro indipendente](COPPIA_TR_RISCONTRO.csv).

## Conti e fonti

Sull’intero storico la simulazione detiene quote contabili del patrimonio netto U44 e liquidità. Le quote replicano il rendimento di U44 dopo i suoi costi. Ogni trasferimento ha altri 15 punti base sul movimentato e due unità di costo fisso stimato. Il peso obiettivo è calcolato sul patrimonio al netto delle commissioni. Il conto è continuo anche a luglio 2026. La fase TR da luglio è stata verificata anche su ciascun ETF, con ordini simultanei accorpati. In quella verifica ogni variante parte dal proprio capitale accumulato fino al 1º luglio. I portafogli completi USA ed Europa e la fase precedente di TR sono simulati al livello del conto. Sono risultati storici prima della fiscalità personale.

Il riferimento U44 collega la storia [U60](../u60/README.md) al tratto USA dell’archivio U44, al tratto europeo U56 e al tratto TR U59. Le 82 rotazioni e le curve quotidiane fino al 2 novembre sono state riconciliate con il [confronto precedente](../u73/confronto_completo/README.md). Le coppie storiche sono quelle identificate da U60 nel piano prima dell’ordine. I casi che U60 classifica come privi di due slot ammissibili mantengono U44. Nell’estensione le coppie provengono dai piani U56 e U59 e, per gli USA, dalla proposta locale con le decisioni effettive del veto U44. Quando U44 mantiene temporaneamente un ETF, il test mensile usa la coppia iniziale. Il cambio di esposizione è testato anche all’apertura successiva per valutare la sensibilità all’esecuzione.

## Riproduzione

Richiede Python con NumPy, pandas e, per il PDF, ReportLab e i font DejaVu. Gli archivi di prezzo sono quelli già identificati da [U46](../u46/README.md), [U59](../u59/README.md) e [U69](../u69/INPUTS.sha256). Includere nella cartella degli input gli ZIP U19 dati e codice, OLC100 SOURCE_FINAL e CAPTURE_RECHECK, OLC100 FORWARD_TOP2 e OLC108. Eseguire dalla cartella U74 con INPUTS impostata alla cartella degli archivi.

```bash
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python studio.py
python coppia.py "$INPUTS"
python verifica_tr.py "$INPUTS/OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip"
python verifica_tr.py "$INPUTS/OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip" --coppia
python rapporto_pdf.py
sha256sum -c RISULTATI.sha256
```
