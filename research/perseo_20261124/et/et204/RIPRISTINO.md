# Replica di ET204

Il rapporto HTML è autonomo. JavaScript attiva il confronto sui panieri e la rimozione dei mesi favorevoli.

In una cartella lab vuota copiare et204. Nella cartella sorella input ripristinare i file privati indicati in [FONTI.txt](FONTI.txt) rispettando i percorsi. [Archivio precedente](https://github.com/AM1975MA/Test/blob/77f4ca27867e5839b796a20cb409d796667a03b6/research/perseo_20261124/et/et203/ARCHIVIO.md). Servono Linux, Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++, unzip e sha256sum. Da lab eseguire

```bash
bash et204/replica.sh
```

Per verificare la consegna estratta senza ricalcolare, usare `sha256sum --quiet -c et204/SHA256SUMS` e `sha256sum --quiet -c et204/RAPPORTO.txt`. Il manifest identifica il pacchetto consegnato, mentre RISULTATI.txt identifica le 27 tabelle aggregate e cinque CSV privati riproducibili. I controlli di replica confrontano questi 32 file e il rapporto.

Per il secondo calcolo ET204 si è ripartiti dai dati già ripristinati dalla replica ET203, condivisi in sola lettura. Sono stati rieseguiti il calcolo dei pesi, i motori di conto, le diagnosi, le revisioni e il rapporto. Le impronte di tutti i CSV e dell’HTML coincidono. Le impronte degli archivi sorgenti sono state verificate separatamente. La sequenza completa di decompressione da cartella vuota non è stata rieseguita in questa prova.

## Indici

Le matrici in tmp204 seguono l’ordine A, C, V, F. Ciascun blocco contiene i 90 panieri e poi il catalogo. Il modello X ha indice 4 nei piani, indice 0 nei conti e colonna 1 negli avvisi. Sono validi i pesi della sola colonna X. Il filtro dei sostituti è già applicato nei piani ET203. La maschera successiva è aperta in tutti i casi. Le matrici lista riportano gli identificativi in ordine. Il valore pari alla lunghezza del catalogo rappresenta cassa. Gli intervalli in dimensionamento.csv includono inizio ed escludono fineEsclusa. Ogni riga è un obiettivo prima delle protezioni. I percorsi di selezione e gli indicatori settimanali congelati restano negli archivi ET203 e ET202B. Le matrici private comprendono obiettivi, posizioni ricostruibili dagli eseguiti, patrimonio, costi e tagli. I file delle fonti non sono redistribuiti nel repository.
