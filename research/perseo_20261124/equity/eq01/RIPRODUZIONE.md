# EQ01 · Controlli dal repository

Per evitare la pubblicazione accidentale delle serie, lavorare fuori dal checkout. Copiare l'intera cartella `equity/eq01` come `stock` dentro una cartella vuota. Eseguire i comandi da quest'ultima cartella con Python 3.12. I percorsi di dati sono relativi alla directory di lavoro.

```bash
python -m pip install -r stock/requirements.txt
(cd stock && sha256sum --quiet -c SHA256SUMS)
bash stock/replica.sh dati
python -B stock/verifica_pubblica.py
```

La modalità dati richiede accesso alla revisione indicata in [DATI.md](DATI.md) oppure la presenza dei mille Parquet originali in `tmpstock/raw`. Controlla l'impronta di ogni file, ricostruisce le matrici e le verifica con una seconda lettura. Il controllo pubblico ricostruisce i due portafogli passivi, i rendimenti mensili, gli undici settori e la distribuzione individuale. Per SPY verifica la coerenza del capitale e del CAGR con i rendimenti mensili depositati. La verifica giornaliera di SPY richiede l'input ETF originale.

## Riproduzione estesa con gli input privati

Nella radice di una copia estratta di Perseo_EQ01.zip, affiancare o integrare la cartella stock aggiornata. Le versioni dei sorgenti storici e dei due calendari di progetto sono in [moduli](moduli). I sei input NPZ di Perseo sono identificati in [dipendenze.sha256](dipendenze.sha256) e inclusi nello ZIP. Evitare di caricare lo ZIP o le directory di lavoro in un repository pubblico.

```bash
sha256sum --quiet -c stock/dipendenze.sha256
python -B stock/passivi.py
python -B stock/rapporto.py
bash stock/replica.sh verifica
```

Il controllo ETF ha riprodotto i pesi di riferimento su quattro configurazioni. Il collaudo sintetico è stato isolato dai dati azionari. Per ripeterlo in un'altra directory vuota, copiare stock, i moduli nella loro struttura originaria e i soli sei NPZ di progetto. Non copiare tmpstock. Generare la directory tmpstock vuota, eseguire la verifica per compilare il modulo C++, poi avviare in sequenza `stock/simulati.py`, `stock/ranking.py`, `stock/pesi.py --prefix`, `stock/conto.py` e `stock/confronto.py` con Python. I risultati simulati sostituiscono i CSV nella sola copia di collaudo. [Esito tecnico](out/collaudo.txt).

La prova U94 sulle azioni reali è separata dai controlli. La sostituzione del selettore ETF richiede ancora una decisione.
