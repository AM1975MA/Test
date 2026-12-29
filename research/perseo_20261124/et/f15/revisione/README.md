# F15 · Verifica indipendente delle stime e dei diari

La replica legge il catalogo W17, le barre F08 e i saldi c1 congelati di F13 Z, I e H. Ricostruisce le settimane ISO, la quota di strumenti in rialzo con scambi ai due estremi, i rendimenti normalizzati, la volatilità e la distanza temporale dal massimo. Usa i soli prefissi che terminano all'apertura h−1. Non importa lo stimatore del progetto.

Una coda rende disponibili le nove etichette da h+27, cinque sedute dopo l'ultimo estremo h+22, anche per gli obiettivi brevi. La durata misura le prime osservazioni consecutive di debolezza a h+6, h+11, h+16 e h+22. Ogni confronto usa 21 variazioni mobili e la fascia nota alla decisione. Le prime tre finestre incorporano parte della storia già nota. La durata massima osservabile è quattro rilevazioni.

Le prime stime richiedono 26 osservazioni mature. Una seconda coda raccoglie gli errori delle ultime 52 previsioni con esito disponibile. Da 13 errori maturi si seleziona la memoria per ciascun obiettivo. Prima si media sui candidati. La replica verifica anche la versione ridotta senza partecipazione. Date, numerosità, scelte di memoria e segnali devono coincidere. La tolleranza assoluta sui decimali è 2 × 10⁻¹². I risultati osservati nei diari si controllano dopo aver concluso le stime e non entrano anticipatamente nel calcolo.

## Riscontro

Su 93 composizioni si contano 31.899 revisioni, 29.016 con previsione e 28.644 valutabili. La prima stima cade il 9 novembre 2020, la prima selezione il 15 marzo 2021. Le 27.342 revisioni con selezione generano 246.078 scelte principali sui nove obiettivi. Di queste, 122.344 scelgono una memoria con partecipazione. Nessuna difformità. Lo scarto massimo delle stime è inferiore a 1,46 × 10⁻¹⁴. Margine minimo osservato di cinque sedute.

La partecipazione a 21 sedute in EU l'8 gennaio 2024 usa 10 strumenti nel catalogo contro una mediana di 137, appena due in una metà. È l'unico avvio di EU FULL a 21 sedute sotto 20 strumenti. Il conteggio sotto 20 è descrittivo e non interviene nelle stime. Gli orizzonti settimanali si sovrappongono e i panieri condividono titoli. I risultati non certificano la disponibilità in tempo reale delle barre e delle rettifiche, la negoziabilità o la qualità delle composizioni storiche. Si assumono corrette le serie di ingresso. Le scelte mensili e l'esecuzione sono oggetto di un controllo distinto.

## Replica

Dalla radice della prova con Python e NumPy, mantenendo le asserzioni attive e impostando DEST sulla cartella di uscita, eseguire il comando seguente.

```bash
python3 -B f15/revisione/verifica.py tmp8/data sim8 sim3 sim13r sim15 "$DEST"
```

Per ciascuna area si producono due CSV con la cronologia dei controlli e la numerosità della platea per orizzonte.
