# ET135B · Verifica indipendente dei mesi esclusi

**La perdita di D rispetto a R in TR resta negativa anche nel caso più favorevole per gli esiti mancanti.** Su 28 mesi principali la differenza di NDCG@10 è −0,01015. Su 33 mesi la differenza media è compresa fra −0,01667 e −0,01051. I limiti descrivono i dati incompleti mantenendo fisse le etichette originali. Non misurano l’incertezza sulle previsioni future.

| Paniere | Mesi principali | Composizione dei dieci | Ordine interno | Somma D − R | Posti 1–2 | Posti 3–10 |
|---|---:|---:|---:|---:|---:|---:|
| USA | 32 | +0,008706 | −0,001335 | +0,007371 | 0 | +0,007371 |
| Europa | 30 | 0 | −0,00049 | −0,00049 | 0 | −0,00049 |
| TR | 28 | −0,01786 | +0,00771 | −0,01015 | 0 | −0,01015 |

I due modi di scomporre il divario rispondono a domande diverse. In TR, i dieci nomi di D includono meno vincitori, in parte compensati da un ordine interno migliore. L’intero divario medio di NDCG@10 in tutti i panieri viene dai posti 3–10. Il saldo T2 può cambiare anche se il contributo dei primi due alla NDCG@10 rimane invariato, perché T2 penalizza i ribassi.

In TR il confronto tra D e X cambia da −0,00280 sul campione principale a +0,00178 su tutti i 33 mesi. D meno I passa da +0,00083 a un valore compreso fra −0,01055 e −0,00460. Queste inversioni segnalano la sensibilità alla scelta delle date.

## Metodo di controllo

Da `research/perseo_20261124/et` eseguire `OPENBLAS_NUM_THREADS=1 python -B et135/review_b.py`. Il programma ricostruisce le posizioni e controlla le impronte degli esiti. Sui cinque mesi aggiunti, i rialzi osservati sono 51, 64, 26, 53 e 45. Pertanto il denominatore ideale usa sempre dieci rialzi. Nei primi dieci delle varie graduatorie mancano rispettivamente 1, 1, 1, 2 e 2 esiti distinti. Si enumerano tutte le combinazioni binarie per ogni data, imponendo un solo esito a ogni ETF nei diversi metodi. Per D meno R restano indeterminati soltanto luglio 2024 e giugno 2025.

Per verificare la componente di composizione si ruotano ciclicamente i dieci nomi, assegnando a ciascuno ogni posizione esattamente una volta. Con sconti additivi questo riproduce la media di tutte le permutazioni. Il resto deriva dall’ordine effettivo. Il contributo delle due fasce è calcolato direttamente dagli sconti originali con identico denominatore.

La replica conferma tutte le 1.805 righe mensili e i 57 riepiloghi di ET135B, comprese entrambe le scomposizioni e i limiti sui dati mancanti.
