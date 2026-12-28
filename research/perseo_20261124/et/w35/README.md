# Perseo ETF · W35 e W35B

28 dicembre 2026 · [Piano prima delle stime](https://github.com/AM1975MA/Test/blob/90ce663e75725c4407ead5c99c6a857b2fa724de/research/perseo_20261124/et/w35/PIANO.md) · [Supplemento dopo la lettura iniziale](https://github.com/AM1975MA/Test/blob/43b52b2089bc9a03bf53faf3ecd68b315758222a/research/perseo_20261124/et/w35/PIANO_B.md) · [W34](../w34/README.md)

**Decisione.** Mantenere BP come riferimento. Nessuna delle 23 varianti W35 supera i criteri sul rapporto rendimento/rischio [fissati prima del calcolo](verdetto.csv). Congelare REL_R per confrontarla con RELATIVA e BP su date inedite, con spread ed eseguiti verificabili. REL_R nasce dopo aver osservato i risultati W35. Le sue stime sullo stesso periodo restano esplorative.

## Prova di esecuzione con capienza del 10% e una seduta di ritardo

CAGR e MaxDD in percentuale, poi Calmar. Capitale iniziale 10.000, 95% investibile a quote intere, 1 per ordine, 15 punti base per lato e 10 aggiuntivi sugli stop. Liquidità infruttifera e valori prima delle imposte. TR in euro nominali con dividendi separati, EU in euro e USA in dollari su serie rettificate. Il volume giornaliero limita gli eseguiti simulati. La liquidità presente all'apertura resta sconosciuta.

| Area | BP | RELATIVA | QUATTRO | REL_R |
|---|---|---|---|---|
| TR | 23,34 / −27,49 / 0,849 | 25,91 / −23,79 / 1,089 | 21,82 / −29,26 / 0,746 | 26,38 / −23,76 / 1,110 |
| USA | 39,16 / −24,26 / 1,614 | 37,69 / −22,23 / 1,695 | 39,16 / −22,23 / 1,762 | 37,53 / −22,23 / 1,688 |
| EU | 11,57 / −23,81 / 0,486 | 11,27 / −23,68 / 0,476 | 9,94 / −23,68 / 0,420 | 11,65 / −23,68 / 0,492 |

Il [conto principale](cataloghi.csv) ammette qualunque volume positivo. Su TR, [12 dei 586 eseguiti](capienza.csv) di QUATTRO superano il volume giornaliero registrato. Per questo la tabella privilegia uno stress già pianificato. Il criterio di giudizio rimane quello originario. Con volume positivo QUATTRO migliora insieme Calmar e Sortino rispetto a BP in [24 metà su 90](panieri.csv), RELATIVA in 62. Con limite e ritardo diventano 29 e 52.

## Risposte ai sei punti

1. Il rendimento netto a 2, 5, 10 e 21 sedute batte la media passata per errore quadratico medio in [40, 29, 19 e 68 metà](qualita.csv). A 21 sedute il guadagno relativo di precisione sui cataloghi è 1,53% TR, 0,33% USA e 0,46% EU.
2. Separare guadagni e perdite facilita la previsione della parte positiva. La differenza fra le due stime batte il riferimento in 30, 15, 14 e 59 metà. DIRETTA, DUE_VERSI, NEUTRA e H02/H05/H10/H21 isolano le scelte di stima senza sostituzione.
3. Dopo un calo di almeno il 3% in cinque sedute, la probabilità di recupero entro cinque chiusure resta sotto il 50% nei [380 casi valutabili](recupero.csv) dei cataloghi. SENZA_VETO dà quindi lo stesso risultato. Nel supplemento la soglia è la frequenza passata di recupero. Su EU si osservano zero recuperi su 15 sopra soglia e 9 su 29 sotto soglia.
4. Su TEMPI, QUATTRO mantiene, dimezza, esce o sostituisce la posizione secondo il [valore stimato al netto del rischio](regole35.py). Fino alla revisione successiva, incluso il ritorno teorico al titolo di partenza, il vantaggio medio di sostituire è [−2,70 punti TR, +0,55 USA e −4,91 EU](azioni.csv). GRADI esclude il cambio, META dimezza, CASSA vende. SCAMBIO e LIBERA isolano la rotazione. DOPO, CONSENSO e COSTO_DOPPIO irrigidiscono i requisiti. BP_Q e BP_GRADI partono da BP.
5. CONTINUA e QUOTE modulano il residuo. ADATTA usa i ranghi di Calmar e Sortino su 24–36 mesi precedenti con almeno 18 sedute di distacco, CRESCITA il solo CAGR. ADATTA ottiene Calmar inferiore su TR e USA e pari su EU. [Scelte mensili](decisioni.csv).
6. Su TR [REL_R](cataloghiB.csv) aggiunge 0,47 punti annui a RELATIVA con limite e ritardo. Interviene dieci volte nel conto principale, tre negli USA e una in EU. Con il solo limite del 10%, [togliere il taglio del 16 dicembre 2024](esclusioniB.csv) porta il vantaggio di Calmar su BP da +0,064 a −0,003.

## Controlli e limiti

Dal 2 gennaio 2020 a ottobre 2026, saldo all'apertura del 2 novembre prima degli ordini. Cataloghi di 1.848, 76 e 159 ETF con 15 coppie di metà per area. Si usano tutti i 93 universi separatamente. Le metà sono dipendenti, così come le [47 finestre di 36 mesi](mobili.csv). Calmar è CAGR diviso per il valore assoluto del drawdown massimo sui saldi alle aperture, senza soglia fissa. Sortino annualizzato con obiettivo zero.

13 obiettivi, almeno 26 settimane mature, selezione mensile fra tre penalità Ridge e media sugli ultimi 13–52 errori maturi, cinque sedute di distacco oltre l'orizzonte. [Controlli](verifiche.csv) su scelte, appartenenza, ordini e saldi, 627 troncamenti e confronto con W34. Nessuna anticipazione rilevata nei controlli. Restano storico riutilizzato, disponibilità passata degli universi ricostruita e fonti U109/F7/U76 verificabili solo in parte. [Intervalli W35](intervalli.csv) e [W35B](intervalliB.csv) separati, 10.000 ricampionamenti sincronizzati su blocchi circolari di sei mesi senza ristima. Il controllo simultaneo riguarda la famiglia di ciascuna prova.

## Replica dalla cartella che contiene W35

Linux, Python 3.12 con NumPy, pandas e SciPy, g++ con C++17, unzip e sha256sum. Per il rapporto servono ReportLab e Inter nei percorsi di [rapporto.py](rapporto.py).

- Estrarre Perseo_W35.zip in una cartella nuova. Eseguire `bash W35/replica.sh --verifica` e `bash W35/replica.sh --statistica` per controllare i file e rigenerare gli intervalli.
- Per ripartire dai dati eseguire `bash W35/replica.sh /percorso/archivi` con i [24 archivi precedenti](input.sha256) conservati separatamente. Per il PDF eseguire `python W35/rapporto.py`.
- Nell'archivio privato, universi.csv.gz e universiB.csv.gz contengono i risultati individuali. Nei file run_ l'ordine dei metodi e dei sette scenari segue [insieme35.py](insieme35.py). I file b_ seguono [supplemento35.py](supplemento35.py). I file stime_ delle metà omettono le matrici dei coefficienti, rigenerabili con stima35.py e verificabili con [stime_originali.sha256](stime_originali.sha256). I cataloghi completi le includono. Le [impronte di consegna](consegna.sha256) si riferiscono al PDF originale e allo ZIP privato.
