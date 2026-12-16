# ET73–75 · Revisione indipendente

**La previsione resta inconclusiva. La regola di peso è respinta.** Nei 58 mesi per mercato da gennaio 2022 a ottobre 2026, solo due scelte differiscono da NETTO. Entrambe sono su Trade Republic. Il numero di confronti utili per misurare il cambiamento di decisione è quindi molto più piccolo del numero di previsioni emesse.

[Protocollo anteriore ai calcoli](https://github.com/AM1975MA/Test/blob/453474fe5346c827bf9479ee3d25c55b4288ed5f/docs/perseo/esperimenti/2026-12-16_ET73-75_v1.md) · [Controllo eseguibile](review.py) · [Criteri completi](out/checks.csv) · [Intervalli](out/intervals.csv)

## Cosa ho ricalcolato

- Ho verificato i calendari sui piani originari e gli otto segnali sui pesi e sulle chiusure anteriori all’ingresso. Per i 246 piani ho applicato separatamente pesi e protezioni al motore ET35, controllando 10.886 valori patrimoniali e 2.748 ordini delle simulazioni appaiate. I benefici al primo cambio e al piano seguente coincidono con ET67.
- Ho riscritto i calcoli ridge e logistici, la selezione delle date ammesse e il ricampionamento, usando i soli esiti maturi fino a due mesi prima. Ho replicato le 174 previsioni e 500 ristime per origine mensile, compresi i conteggi delle conferme e i quantili. Scarto massimo delle stime puntuali inferiore a 6 × 10⁻¹⁵. Tutte le decisioni coincidono. Nessun ricorso al ripiego sul residuo.
- Ho rieseguito i 60 percorsi continui nei quattro scenari e controllato 27.848 ordini, 180 riepiloghi e 4.920 variazioni mensili. Sui 1.000 conti casuali TR ho verificato le date selezionate, i CAGR e i cali massimi a partire dalle curve, i conteggi e le commissioni di 498.808 ordini. Ho rieseguito integralmente 11 di questi conti, uno ogni cento e l’ultimo.
- Ho ricostruito le 63 righe di intervalli su due famiglie distinte, con 12.000 ricampionamenti di mesi comuni per ciascuna lunghezza di blocco. Nessun intervallo non degenere esclude zero, nemmeno con blocchi di tre o dodici mesi. Ho controllato le 48 righe dei criteri, incluse due non applicabili.

## Requisiti decisivi

Le riduzioni dell’errore quadratico medio sono espresse in punti percentuali al quadrato. Gli scarti di CAGR e di calo massimo sono in punti percentuali. Nelle righe con tre confronti riporto il risultato peggiore fra NETTO, E14 e UNICA.

| Misura | Requisito per conto | USA | EU | TR |
|---|---:|---:|---:|---:|
| Decisioni diverse da NETTO | ≥ 5 | 0 | 0 | 2 |
| Limite inferiore della riduzione di errore contro NETTO | > 0 | −0,834 | −0,069 | −0,057 |
| Limite inferiore contro zero | > 0 | −3,281 | −1,086 | −1,010 |
| ΔCAGR base minimo | ≥ +0,50 | 0,00 | 0,00 | −0,36 |
| ΔCAGR minimo negli stress | ≥ 0 | 0,00 | 0,00 | −0,47 |
| Peggioramento massimo del calo | ≤ 1 | 0,00 | 0,00 | +3,17 |
| Crescita log relativa annua minima senza i tre mesi migliori | > 0 | 0,00 | 0,00 | −2,86 |
| Conti casuali a pari CAGR o migliori | ≤ 5% | Nessuna scelta attiva | Nessuna scelta attiva | 36,7% |

## Controprove

A gennaio 2024 su TR, DUE evita un intervento che a parità di saldo iniziale perde 1,07 punti fino al cambio. A luglio 2026 introduce un intervento che perde 2,35 punti. La perdita dei primi cinque giorni è di 2,22 punti. Il secondo intervento ottiene appena 378 conferme su 500, tre sopra la soglia. Le due simulazioni isolate partono ogni volta dal saldo E14. La loro somma non rappresenta il risultato composto dei conti.

Nel conto continuo TR il vantaggio di CAGR di +0,53 punti rispetto a E14 scompare già neutralizzando la differenza di rendimento di un unico mese fra novembre 2022, novembre 2023, dicembre 2023 e aprile 2025. Neutralizzando solo novembre 2022 lo scarto diventa −1,29 punti. È una scomposizione aritmetica sui mesi di calendario a stato successivo invariato. [Omissioni](out/omissions.csv) · [Scelte attive](out/active.csv)

**Limite.** La revisione usa gli stessi archivi del progetto e lo stesso motore di esecuzione. Resta aperta la verifica indipendente della disponibilità storica delle informazioni e dei prezzi allora eseguibili. La soglia delle cinque sedute proviene da questo stesso storico. Servono osservazioni nuove, previsioni datate prima dell’apertura e un numero sufficiente di scelte discordanti. Il periodo 2027–28 è osservativo e la potenza congiunta resta da dimostrare.

Per replicare, eseguire `python et73/review.py` dalla cartella et dopo la preparazione di ET64_ROOT e il calcolo delle misure, come in `replica.sh`. La verifica legge i risultati e termina al primo disaccordo.
