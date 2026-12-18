# ET136 · Controprova indipendente del rango futuro

18 dicembre 2026 · [Protocollo](https://github.com/AM1975MA/Test/commit/11ae304fb1a83eedca80b0e80c47bae66c342213) · [Graduatorie congelate](https://github.com/AM1975MA/Test/commit/a0a925582c13e93ae0d7716b84ab4c01ff97f85e)

**Il candidato adattivo A non supera i criteri di avanzamento.** Migliora in media la correlazione di rango rispetto a R, ma rimane sotto I nei tre panieri. I applica l’ordine ORIG ai soli dieci di R. La correlazione di A con il rango futuro non supera in modo robusto il valore atteso di zero di una permutazione casuale dei dieci.

| Paniere | Mesi dal 2024 | Spearman R | Spearman I | Spearman A | A − R | A − I | A − U |
|---|---:|---:|---:|---:|---:|---:|---:|
| USA | 33 | −0,05859 | +0,07622 | +0,00386 | +0,06244 | −0,07236 | −0,00955 |
| Europa | 34 | −0,05062 | +0,00214 | −0,01141 | +0,03922 | −0,01355 | +0,00463 |
| TR | 32 | +0,01212 | +0,06515 | +0,03144 | +0,01932 | −0,03371 | 0 |

Il miglioramento dovuto ai pesi variabili rispetto ai pesi uguali U è incerto in tutti i panieri. Eliminati i tre mesi più favorevoli alla differenza A − R, questa scende rispettivamente a +0,00485, −0,02190 e −0,01505. Nelle sole 28 date principali ET135 in TR, la correlazione di A scende da +0,03144 a +0,01342.

## Riconoscimento dei primi due

Il recupero conta quante delle due prime posizioni previste sono occupate da ETF effettivamente nei primi due della decina il mese successivo. Sotto una permutazione casuale se ne recupera in media il 20%. La quota non misura la probabilità di averli indovinati entrambi.

| Paniere | R | I | A | Accuratezza A su coppie a rischio simile | Coppie comparabili |
|---|---:|---:|---:|---:|---:|
| USA | 20/66 | 16/66 | 11/66 | 46,42% | 115 |
| Europa | 17/68 | 17/68 | 13/68 | 50,64% | 296 |
| TR | 15/64 | 16/64 | 17/64 | 54,70% | 165 |

Le accuratezze sono medie di proporzioni mensili. Le coppie dello stesso mese condividono strumenti. Quelle a rischio simile con estremi di segno opposto sono soltanto 14, 12 e 12, distribuite su 10, 9 e 5 mesi. Il confronto del segno è troppo ristretto per trarne una conclusione generale.

In USA il saldo ponderato di A nei primi due sale da 0,03030 a 0,11922 rispetto a R. I ribassi forti scendono da 18 a 9, ma i rialzi forti scendono da 20 a 18. Il miglior saldo è compatibile con un peggior riconoscimento dei due vincitori interni.

## Replica

Da `research/perseo_20261124/et`, eseguire `OPENBLAS_NUM_THREADS=1 python -B et136/review.py` per ricostruire gli ordini. Aggiungere `--score` per le misure e le bande dopo il deposito. Il programma riusa il lettore di archivi della revisione ET132 e ricostruisce autonomamente R e I. Le stime sono ottenute con minimi quadrati aumentati e scomposizione ai valori singolari. Lo scarto massimo fra i 240 vettori di coefficienti è inferiore a 1,3 × 10⁻¹⁵. Concordano i 60 vettori di pesi e le posizioni dei 1.740 elementi su 174 piani in otto ordinamenti.

Le 167 decine a scadenza con tutti gli esiti osservabili non presentano parità di rendimento. Il campione principale copre 99 mesi-paniere. Le bande simultanee usano le stesse estrazioni circolari del protocollo, calcolando direttamente i punteggi per i mesi estratti. Nessuna banda esclude zero con blocchi di tre mesi. Con blocchi di sei mesi è negativa solo quella del recupero dei primi due di Q rispetto a R negli USA. Con dodici mesi quattro bande escludono zero, tutte negli USA. Lo storico è già stato esaminato in prove precedenti.

La verifica indipendente conferma tutte le 243 righe di sintesi, incluse le attese casuali e i sottoperiodi, e tutti i 270 risultati delle bande simultanee. Per ogni piano coincidono le impronte delle variabili e delle posizioni successive alla decima.
