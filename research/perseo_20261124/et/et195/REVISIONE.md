# ET195 · Verifica e replica

[Piano originario](PIANO.md) e [impronte dei settori](MAPPE.txt) depositati prima del calcolo. Tutti i cinque quesiti coperti nei limiti del piano. Le esposizioni indirette, un nuovo addestramento sul catalogo ridotto e una conferma su dati futuri restano fuori perimetro.

## Verifiche

- Classificazione per mandato congelata separatamente dagli esiti. La documentazione sui casi incerti e le tabelle sono nel pacchetto privato. Alle otto esclusioni TR non corrispondono strumenti analoghi nei due cataloghi di controllo. Altri casi invariati, comunicazioni USA e semiconduttori EU.
- [Verifica delle coppie](revisione/verifica_coppie.py) indipendente sul primario TR per 91 universi e 106 date dal 2020, assumendo le proposte F7 come input e ricostruendo i veti. Zero scarti su 270.088 celle e 317.044 modalità. [Ammissibilità](revisione/verifica_esclusioni.py) confermata sulle 674.674 coppie non vuote dei due rami e 964 proposte F7 nei 41 casi integri o attivi.
- Casi integri identici a ET192–193 su decisioni giornaliere e 81 valori per ogni configurazione. Il motore riutilizza solo input identici a parità di area, paniere e modello. [Verifica indipendente](revisione/verifica_conti.py) e [saldi](revisione/saldo.cpp) su 72.920 percorsi-scenario e 34.295.940 eseguiti. Con riusi 98.280 e 46.289.250. Nessun escluso negoziato, nessuno stop mancante, errore massimo assoluto sui saldi sotto 10⁻⁹. [Verifica interna](out/audit.csv). Ricalcolate le 720 righe di esiti e 360 dei controlli, incluse le soglie. Nessuna anomalia.
- Replica partendo dai 138 file in INPUT.txt, uguaglianza binaria dei 59 risultati intermedi e finali NPZ e NPY, CSV e rapporto. Durante la verifica la compressione parallela si è interrotta per EU. Ricalcolo separato concluso e verificato. Lo script distribuito esegue i conti per area in sequenza. Verificata anche la decompressione senza perdita dei tre archivi ordini. Test JavaScript delle 90 combinazioni area, esclusione e periodo.

## Convenzioni

Tre cataloghi e 90 panieri ET182 per area, 30 per ciascuna taglia 40%, 60%, 80%. Capitale iniziale 10.000 USD in USA ed EUR in EU/TR. Quote frazionarie. Costo 15 pb per lato più una unità per ordine. Stress da 30 pb, un’apertura di ritardo, entrambi con altri 10 pb sugli stop. Periodi 34 e 58 mesi alle aperture fino al 2 novembre 2026. CAGR su giorni effettivi divisi per 365,2425. Sharpe con deviazione standard campionaria e Sortino con radice della media dei quadrati delle sole parti negative sull’intera serie. Rendimenti mensili semplici, soglia zero, annualizzazione √12.

[Filtri ET193](analisi.py) applicati a ogni conto prima di riassumere. CAGR almeno un punto oltre UNICA e almeno quanto F7. Calo aggiuntivo massimo di un punto su quattro scenari. Vantaggio non negativo nei tre stress e positivo anche senza i tre maggiori mesi di vantaggio in log. UO e X migliorano la base senza O_7. La colonna passa non è applicabile a UNICA. In esiti.csv, diffU è differenza fra mediane, deltaU è mediana delle differenze, diffIntegro e medianaDiff confrontano col proprio universo iniziale. Senza1 e senza3 misurano il rendimento relativo cumulato dopo le omissioni.

[Bande](bande.py) del CAGR a 34 mesi, 4.000 calendari comuni per lunghezza, blocchi circolari di 6 mesi e sensibilità 3 e 12, seme 20261222 più lunghezza. Massimo scarto assoluto standardizzato al 95% su 508 confronti utilizzabili, 24 degeneri su 532. A sei mesi sette scarti diversi da zero su controlli USA ed EU contro il proprio integro, nessuno in TR. Diagnosi con pochi blocchi effettivi, non corretta per tutte le precedenti ricerche.

## Istruzioni

Estrarre Perseo_ET195.zip e Perseo_ET195_input.zip nella stessa directory. Linux x86-64, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, g++ 14, Bash. Dalla radice eseguire `bash et195/ripeti.sh`. Le impronte verificano i file nella versione originale dell’ambiente. Versioni diverse possono dare lievi differenze. L'elenco ORIGINE.txt include anche i pacchetti di consultazione. INPUT.txt elenca il sottoinsieme necessario.

Per leggere le singole operazioni senza rieseguire tutto, estrarre anche i tre archivi ordini nella stessa directory e usare `python et195/archivia.py estrai` con zstd installato. Si può aggiungere una sola sigla di area. Verificare con `(cd tmp195 && sha256sum -c ../et195/RISULTATI.txt)` dopo il ripristino completo. In conti_AREA.npz, pointers[esclusione,paniere,modello] identifica la riga in ordini_AREA.npz. Le tre dimensioni seguono base195.py, catalogo in ultima posizione. Ogni riga ha quattro scenari, sizes scandisce fills in ordine di riga e scenario. Anche i risultati nativi e i controlli contengono le date. Analisi di ricerca riservata.
