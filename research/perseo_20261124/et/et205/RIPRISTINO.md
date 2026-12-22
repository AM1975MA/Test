# Replica ET205

Il rapporto HTML è autonomo. JavaScript attiva le 80 combinazioni di conto, scenario e confronto.

In una cartella lab vuota copiare et205. Nella cartella sorella input ripristinare i file privati elencati in [FONTI.txt](FONTI.txt) rispettando i percorsi. [Archivio ET204](https://github.com/AM1975MA/Test/blob/bfee15bb157662636eeb58f4b30c60744301e17d/research/perseo_20261124/et/et204/ARCHIVIO.md). Servono Linux, Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++, unzip e sha256sum. Da lab eseguire

```bash
bash et205/replica.sh
```

Per controllare la consegna estratta senza ricalcolare, usare `sha256sum --quiet -c et205/SHA256SUMS` e `sha256sum --quiet -c et205/RAPPORTO.txt`. Il manifest identifica il pacchetto consegnato, mentre RISULTATI.txt identifica le 32 tabelle aggregate e sette CSV privati riproducibili. Per la sola logica dei grafici è disponibile `node et205/test_viste.cjs`.

La seconda esecuzione ha usato gli input già ripristinati della replica ET204. Sono stati ricostruiti i piani incrociati, compilati i motori ed eseguiti i conti, la prova aggiuntiva di aprile, le analisi, le verifiche e il rapporto. Coincidono le impronte di tutti i 39 CSV e dell’HTML. Le impronte degli archivi sorgenti sono state verificate separatamente. La sequenza completa di decompressione da cartella vuota non è stata rieseguita. La replica sugli stessi dati è un controllo tecnico.

## Dati e indici

Matrici principali in tmp205 nell’ordine A, C, V, S e T. Ogni blocco comprende 90 panieri seguiti dal catalogo. X ha indice 4 nei piani, indice 0 nei conti e colonna 1 negli avvisi. Sono validi i pesi della sola colonna X. La lista è già applicata alla selezione dei sostituti in ET203. I piani e i punteggi originali sono negli archivi precedenti.

La chiave sensore contiene i pesi per il rilevatore. Le prime tre varianti usano il percorso originale del motore. S e T passano quel vettore separatamente. La chiave shock indica la seduta di attivazione effettiva nel motore dopo l’eventuale ritardo. Il divario è sempre riferito alla seduta precedente il piano. I due blocchi aggiuntivi aprile_L e aprile_P corrispondono al ripristino sui soli tre piani indicati in APRILE.md e a quello sui piani complementari. I file tagli registrano le quantità limitate. I file sorgente e i dettagli di mercato restano negli archivi privati.

Nei CSV dei fattori SvV significa S meno V, e analogamente per gli altri confronti. Gli scarti sono frazioni, da moltiplicare per 100 per i punti percentuali. Un calo massimo minore produce una differenza negativa nei CSV. Il grafico mostra il beneficio col segno opposto per orientare i miglioramenti verso l’alto.
