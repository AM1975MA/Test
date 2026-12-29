# Replica di ALFY-01B

29 dicembre 2026 · [Piano](PIANO.md) · [Rapporto](README.md) · [Impronte del progetto](../inputs.sha256)

La revisione pubblicata conserva le misure aggregate, compresi gli esiti negativi. Usare una copia separata del ramo, Python 3.12 con le dipendenze in [uv.lock](../uv.lock), Poppler con pdftotext e, per la figura facoltativa, Matplotlib 3.10.8. Non attivare l’ottimizzazione Python che sopprime le asserzioni. Eseguire prima la [verifica ALFY-00](../REPLICA.md). La funzione require confronta le impronte del controllo sintetico prima dell’analisi.

## Input e disponibilità

La variabile ALFY_ARCHIVES deve puntare alla cartella privata degli ZIP del progetto. Per questa fase occorrono OLC108, W17, W18 ed EQ17 nelle versioni elencate in inputs.sha256. I dati di mercato originari restano separati. Le cache FT e Yahoo di EQ17 sono estrazioni del fornitore e precedono logicamente la procedura di correzione. La loro presenza in archivio non prova quando il contenuto fosse osservabile. Gli altri pannelli di EQ17 sono usati solo per il confronto.

Sono state verificate le impronte SHA-256 di **405 file esterni**. Gli indici e le liste correnti cambiano. Il controllo si ferma se manca la versione congelata o se quella in rete ha contenuto diverso. Un errore di accesso non è una prova di indisponibilità storica. Per una replica identica servono le copie private corrispondenti. In assenza di tali copie si possono controllare le tabelle pubblicate e i dettagli di audit consegnati, senza ricostruire integralmente i dati.

- [Indici e cataloghi](results/web.csv), [lancio italiano](results/tr_launch_source.csv), [SEC N-CEN](results/ncen.csv), [indice FIRDS](results/esma_index.csv), [archivi di fine mese](results/esma_month.csv), [altre settimane](results/esma_week.csv), [controllo finale](results/check.csv) e [ritentativi](results/retry_firds.csv).
- [Listini USA storici](results/us2021.csv), [finance-dataset v116](https://www.kaggle.com/datasets/benjaminpo/finance-dataset/versions/116) e [stocks-and-etfs-prices v1](https://www.kaggle.com/datasets/malik1641/stocks-and-etfs-prices/versions/1). Priorità per simbolo W18 USA, cache Yahoo, us_prices, US2021, us_old. Una sola fonte per simbolo, senza unire intervalli di provider diversi. La scelta stessa è retrospettiva. Un ticker presente in un archivio a data fissa o nel registro non prova da solo che ogni sua quotazione appartenga a un ETF.
- I registri di ricerca delle fonti non sono tutti ingressi di calcolo. Non rigenerare i manifesti originali per far coincidere una versione diversa dei dati. La cartella privata di lavoro è b01/private/source. Per tentare di recuperare le copie mancanti dagli indirizzi registrati si può eseguire python freeze_sources.py --fetch. La verifica resta obbligatoria.

## Sequenza

Dalla radice alfy, con l’ambiente già attivato e ALFY_ARCHIVES impostata a un percorso assoluto.

```bash
set -euo pipefail
python run.py verify
cd b01
export PYTHONPATH=.. OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 POLARS_MAX_THREADS=3
python freeze_sources.py
python sec.py
python venues.py
python raw.py
python us.py
python diagnose.py
python recheck.py
python evidence.py
python reconcile.py
python outages.py
python countercheck.py
python -m pytest -q -p no:anyio tests_b.py | tee results/tests.txt
python gate.py
python gate.py --require-02
```

Per questa revisione l’ultima istruzione deve fermarsi con codice 2. Il comando senza argomenti produce [gate01B.json](results/gate01B.json). Si tratta di una verifica di esclusione, che non rilascia autorizzazioni per nuovi archivi senza una nuova validazione completa. L’eventuale grafico si rigenera separatamente con python plot.py.

## Come leggere i risultati

- I file per seduta riportano observed (OHLC coerenti con volume positivo), liquid (ADV21 ≥ 1 milione e volume positivo a t), strict (anche 21 volumi positivi), complete (anche 252 rendimenti validi e deviazione standard a 21 sedute positiva), reference (osservazione collegata al registro), check (complete più riscontro), cost_usable (spread calcolabile fra i check), after_clones (deduplicazione su check). Le ultime due colonne sono rami paralleli. La riga invalidata resta separata in diagnostic_invalidated.csv. I valori correnti sono quelli di quality.csv.
- I dati giornalieri hanno date locali di borsa e una riga per seduta. Il filtro dei cloni usa componenti connesse e ordinamento stabile. La prova supplementare sui volumi zero è in TR_coverage.csv ed EU_coverage.csv. Non altera i pannelli principali. Le date del lancio sono applicate ai riepiloghi TR dopo aver calcolato il pannello geografico. La versione FT è sempre separata.
- Per le ammissioni si usa soltanto una comunicazione precedente alla decisione. Un nuovo abbinamento di un ticker, un cambio di simbolo, la leva dichiarata o una cessazione segnalata nella serie interrompono il riferimento USA dopo la pubblicazione. Mancano quotazioni con data di pubblicazione verificabile e stati negoziabili giornalieri. L’uso di elenchi attuali a monte impedisce di dichiarare causale la selezione sull’intero periodo.
- Per ogni blocco fino a 240 strumenti sono stati ricalcolati gli indicatori dopo troncamento e azzeramento del futuro al 4 maggio 2022 e al 1° agosto 2025. I test verificano anche le pubblicazioni a quattro date, la corrispondenza tra calendari, tempi di esecuzione e target, le soglie, le operazioni societarie, l’integrità delle aggregazioni e i casi FT. Tre file XML distanti tra loro sono stati riletti con un secondo parser. Il superamento verifica gli algoritmi sui dati forniti e non risolve il rischio delle informazioni assenti a monte.
- Si possono controllare impronte di codice, manifesti e risultati della revisione con sha256sum -c SHA256SUMS prima di rigenerare i file. Il tempo dei test può variare.
