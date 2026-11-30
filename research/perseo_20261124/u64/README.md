# Perseo U64 · Modello locale Trade Republic

Il [rapporto](RAPPORTO_PERSEO_U64.md) descrive il catalogo, il confronto fra modelli e i limiti storici. Il [protocollo](PROTOCOLLO.md) fissa la regola di identità e i parametri. Un ISIN può comparire molte volte nel tempo; a una data decisione ogni famiglia ha un solo voto.

## Riproduzione dai pannelli pubblicati

Con Python 3.11 o successivo, NumPy, pandas, SciPy e scikit-learn, dalla cartella U64 eseguire:

```bash
OPENBLAS_NUM_THREADS=1 python ranking_tr.py
OPENBLAS_NUM_THREADS=1 python verifica.py
```

Entrambi i pannelli congelati contengono le date di segnale, entrata e uscita, gli ISIN rappresentanti, le caratteristiche già ordinate per famiglia e gli esiti ai due ritardi di esecuzione. Il controllo indipendente ripete otto regressioni per ciascun universo, verifica gli ISIN e le famiglie di ogni riga e ricostruisce tutte le prime due posizioni. Le regressioni preservano una riga per famiglia e uguale peso totale per mese. I giorni di entrata/uscita del pannello si riferiscono alla convenzione principale; la seconda convenzione sposta entrambi di una seduta Xetra.

## Ricostruzione delle serie di partenza

1. Preparare una directory di lavoro e una per gli archivi originali. Dal file PERSEO_U19_DATI_COMPLETI.zip estrarre data/TR1846_CLASSIFICATION.csv nella directory di lavoro in review_src/u19_raw/data/. Copiare OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip nella directory degli archivi.
2. Salvare il PDF di Trade Republic Italia come TR_IT_source.pdf e convertirlo in tr_it.txt con pdftotext -layout. Salvare il file csv/basic_info.csv della revisione e29daaf3ecd96871fa757b481c1dd44a662c36c8 di albertored/etfdb come etfdb_basic.csv. Le impronte dei file consultati sono in [QA.json](results/QA.json). L'elenco del broker allo stesso URL può cambiare.
3. Per recuperare i profili mancanti e le curve, occorrono curl, httpx e lxml. FONTI_INDICI.csv integra i benchmark con documenti identificati per ISIN. FONTI_CURVE.csv registra tutte le curve richieste, include i sei riscontri indipendenti e conserva un'impronta SHA-256 del contenuto normalizzato. Per ripetere la verifica di provenienza, il file dei riscontri contiene gli ISIN di CONFRONTO_FONTI.csv.

```bash
export U64_WORK=/percorso/lavoro
export U64_INPUT=/percorso/archivi
python collect.py metadata --work "$U64_WORK"
python collect.py charts --work "$U64_WORK" --tickers results/FONTI_CURVE.csv
python catalogo.py --work "$U64_WORK" --inputs "$U64_INPUT"
OPENBLAS_NUM_THREADS=1 python ranking_tr.py --work "$U64_WORK"
OPENBLAS_NUM_THREADS=1 python verifica.py --work "$U64_WORK" --inputs "$U64_INPUT"
```

I primi due comandi leggono servizi pubblici. La riproduzione dai pannelli archiviati rimane disponibile indipendentemente da revisioni o ritiri delle serie dei fornitori.

[Catalogo ufficiale italiano](https://assets.traderepublic.com/assets/files/IT/Instrument_Universe_IT_en.pdf) · [Metadati alla revisione usata](https://github.com/albertored/etfdb/blob/e29daaf3ecd96871fa757b481c1dd44a662c36c8/csv/basic_info.csv) · [Esempio di profilo e curva pubblici](https://www.justetf.com/en/etf-profile.html?isin=IE00B5BMR087)
