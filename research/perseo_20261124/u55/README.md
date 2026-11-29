# Riproduzione U55

Il [rapporto](RAPPORTO_PERSEO_U55.md) confronta U53 e U44 su EU165 dal 1º luglio al 12 novembre 2026. Il [protocollo congelato](PROTOCOLLO.md) precede il replay. Le curve pubblicate sono normalizzate alla prima apertura della finestra.

Preparare gli input di [U48](../u48/README.md), [U51](../u51/README.md) e [U52](../u52/README.md), mantenendo `review_src`, gli altri archivi estratti e `u52_conferma_coppia/results/NAV.csv`. Eseguire dalla stessa radice del replay. Nelle istruzioni, `Test` indica la directory della checkout.

Tenere sotto `u55_data/captures` una copia di ciascuno degli archivi elencati in [QA_RANKING.json](results/QA_RANKING.json). A parte serve `PERSEO_U19_CODICE_RISULTATI.zip` con SHA-256 `8b5548d2bc52e9fb95f561c1fd7d0b2251974007537a0f6be31e787f7e3e0baf`. Dall'archivio U19 estrarre in `u55_data/u19` i file `*.py`, `results/CONTEXT_FITS.json` e `results/fits/EU_2026/PREDICTIONS.pkl`, preservando i percorsi. Estrarre in `u55_data/u19/rebuild` questi sottoalberi mantenendo il percorso dell'archivio.

| Archivio | Sottoalbero richiesto |
|---|---|
| PERSEO_U19_MODELLI_EU.zip | `results/fits/EU_2026/` |
| EU_Original39_RH50_Checkpoint_20261031.zip | `eu_original_retest_20261031/inputs/eu/source_v4/input/EU165_SPECIALISTS_20261029/` |
| OLC07_Calendario_Risultati_20261101.zip | `olc07_calendar_20261101/phases/P0/src/frontier_helpers.py` |

Con Python 3.12, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, joblib 1.5.3 e XGBoost 3.1.1, inclusa la distribuzione CPU, eseguire

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B Test/research/perseo_20261124/u55/score55.py --inputs u55_data
python -B Test/research/perseo_20261124/u55/run55.py --inputs u55_data
(cd Test/research/perseo_20261124/u55 && sha256sum -c PROTOCOLLO.sha256 && sha256sum -c RISULTATI.sha256)
```

| File in `results/` | Contenuto |
|---|---|
| `SCORES_LOCAL_EU.csv` | Graduatorie, punteggi U19, memoria contestuale |
| `COPERTURA_BARRE_RANKING.csv`, `CONTROLLI_RACCORDO.csv` | Copertura di fonte, scale e apertura per strumento |
| `COPERTURA_RANKING_U44.csv`, `MAPPING_U20.csv`, `VETO_U44.csv` | Punteggi disponibili e trasferimento delle decisioni, con eventuali azioni di veto |
| `CONTI.csv`, `NAV.csv` | Rendimenti, drawdown alle aperture, spese, conti giornalieri |
| `ORDINI_STOP_RIENTRO.csv`, `OPPORTUNITA.csv`, `PEER.csv`, `EVENTI.csv` | Scambi di stop e rientro, ammissibilità, diagnosi dei peer ed esiti appaiati |
| `QA_RANKING.json`, `QA_REPLAY.json` | Riconciliazione delle graduatorie e delle curve con i riferimenti d'archivio |

I punteggi e i rendimenti nei CSV sono in frazioni. I rapporti in `PEER.csv` si riferiscono alla volatilità dell'ETF riacquistato. `EVENTI.csv` contiene solo l'intestazione in questa finestra perché nessun sostituto è ammissibile.
