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

## Prova attiva confermata

Per ripetere il confronto, estrarre l'archivio privato originale Perseo_EQ01.zip, sostituire la sua cartella stock con la versione attuale di eq01 e lanciare dalla radice `bash stock/replica.sh modello-u94`. Il programma ricostruisce anche i passivi necessari alla diagnosi degli anni. Per la sola consultazione basta [il rapporto autonomo](Perseo_EQ01_attivo.html). La cartella pubblica non contiene gli NPZ delle fonti. La consegna privata Perseo_EQ01_attivo.zip include la versione aggiornata di stock e i risultati numerici completi. I dati grezzi restano nell'archivio iniziale.

Una seconda esecuzione isolata, usando le stesse sorgenti con controllo delle impronte, ha restituito rank.npz, q.npz, pesi.npz e conti.npz identici byte per byte. Gli ordini e le quote frazionarie sono simulati. Il pannello q viene rigenerato dai dati originali. [Impronte del calcolo](risultati.sha256). La verifica controlla la ripetibilità sulla medesima fonte, senza certificare date di quotazione storica o corretta esecuzione sul mercato.

[Procedura e verifiche](AVVIO.md) · [Log](out/calcolo.txt) · [Segnali e titolari](out/piani.csv) · [Tempi di addestramento](out/pesi_tempi.csv) · [Coefficienti U94](out/rank_u94.csv) · [Proposte F7](out/rank_f7.csv) · [Ordini del caso principale](out/movimenti.csv) · [Saldi](out/quadratura.csv) · [Secondo calcolo dai flussi](out/audit.csv). I codici O_7 nei piani identificano le azioni secondo l'ordine del manifesto a partire da 1. Zero indica assenza di segnale.
