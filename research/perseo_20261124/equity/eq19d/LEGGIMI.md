# Replica EQ19D

Per il controllo rapido estrarre il pacchetto, entrare in work ed eseguire con Python 3.12, pandas 2.2.3 e NumPy 2.3.5.

    sha256sum -c eq19d/privati.sha256
    python eq19d/riscontro.py

Per la replica completa ripristinare [EQ19C](https://github.com/AM1975MA/Test/blob/e637dd2c52ac1cb094fa73372eaa38a726465795/research/perseo_20261124/equity/eq19c/LEGGIMI.md) e le dipendenze EQ19B, poi sovrapporre le cartelle di questo pacchetto. Lo SHA-256 del pacchetto privato Perseo_EQ19C.zip è 8fb59d4433ef4e34eaeeef62d02bf8d569626f61fb66e1980674868b0dbcdf27. I prezzi originali restano nelle fonti private precedenti. Per file compressi rigenerati distinguere metadati di compressione dal contenuto. Non occorre riaddestrare i modelli.

    sha256sum -c eq19d/input.sha256
    python eq19d/simula.py
    python eq19d/verifica.py
    python eq19d/gambe.py
    OPENBLAS_NUM_THREADS=1 python eq19d/statistiche.py
    python eq19d/rischio.py
    python eq19d/tratti.py
    python eq19d/riscontro.py
    python eq19d/rapporto.py

Per il rapporto serve markdown2. La simulazione usa g++ C++17. Il controllo è interno. R149 è il riferimento a due ETF, META lascia metà in cassa solo nei piani completi. PRIMO e SECONDO destinano il 100% a un solo equivalente nei piani completi. Il codice 1848 nel piano è il posto libero. U109 è il confronto locale. Il catalogo è j=90. I panieri vanno da 0 a 89. In sensibilita.csv j=−1 indica la mediana delle differenze, 0 e 3 sono base e stress nella colonna scenario. In contrasti.csv usare inf_estesa e sup_estesa. Le misure sono frazioni, i costi e i saldi sono in euro. La colonna quota_picco_comune misura il contributo rispetto al capitale di ciascun conto all’inizio della medesima finestra. I gruppi in tratti.csv sono definiti dalle scelte R149 anche per U109. Le analisi per sottoperiodo, le omissioni favorevoli al primo e il taglio descrittivo di correlazione in tratti.py sono esplorativi. Nessuna soglia usata per gli ordini.
