# Replica EQ19C

Dal livello work eseguire `python eq19c/riscontro.py` con Python 3.12, pandas 2.2.3 e NumPy 2.3.5. Le serie e i risultati sono frazioni, i costi e i saldi sono in euro. j=90 indica il catalogo. I 90 panieri sono j=0…89. CASSA è la variante, R149 il ripiego EQ19B, U109 il controllo locale. Le colonne inf_estesa e sup_estesa sono le bande simultanee sugli otto confronti.

Per ripetere la simulazione ricostruire work con le istruzioni della [replica EQ19B](https://github.com/AM1975MA/Test/blob/a61d624d271e9d9364c5a253a84c46c83a240f37/research/perseo_20261124/equity/eq19b/LEGGIMI.md). Archivio privato Perseo_EQ19B.zip con SHA-256 4d2ea4de920fa87188bc6c56d3b2cf26bb0059d62fad7d89439440aec89b7a27. Copiare la cartella eq19c in work. Verificare input.sha256 prima di avviare i calcoli. Per i contenitori compressi ricreati confrontare anche il contenuto decompresso se varia la data di compressione. Per la riproduzione esatta usare le scelte congelate di EQ19B.

    sha256sum -c eq19c/input.sha256
    python eq19c/simula.py
    python eq19c/verifica.py
    OPENBLAS_NUM_THREADS=1 python eq19c/statistiche.py
    python eq19c/controllo.py
    python eq19c/riscontro.py

Il controllo giornaliero ricostruisce le posizioni dagli eseguiti. Le colonne log_cassa e log_locale di calo_copertura.csv sono contributi logaritmici. Il codice applica i controlli in sequenza sullo stesso ambiente. Non è una revisione esterna. Il pacchetto privato contiene scelte, saldi, ordini e serie. Per ripristinarli in Test verificare i file con privati.sha256. I prezzi originali restano negli archivi di origine.
