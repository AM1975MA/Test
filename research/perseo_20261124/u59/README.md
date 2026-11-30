# Perseo U59

[Rapporto](RAPPORTO_PERSEO_U59.md) · [Protocollo](PROTOCOLLO.md)

## Riproduzione

Preparare la radice del replay storico come indicato in [U58](../u58/README.md), includendo gli archivi U45–U48, U51, U19 e il checkpoint U20–U27. Serve il codice U47 estratto in `u47_robustezza`, con `review_src` e gli altri input accanto.

| File o archivio | Uso |
|---|---|
| `OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip` | Quotazioni, controlli e mapping ISIN del mercato TR1846 |
| `PERSEO_U19_DATI_COMPLETI.zip` | Primi 1.846 ISIN, pannello prezzi fino al 1º luglio e serie stimate |
| `PERSEO_U19_CODICE_RISULTATI.zip` | Sorgenti originali U19 e U20, modelli di contesto, previsioni TR archiviate e cluster EU |
| `PERSEO_U19_MODELLI_TR.zip` | Modelli TR 2026, imputer e manifest congelati |
| Tre archivi OLC100 del [README U55](../u55/README.md) | Barre USA di raccordo e graduatorie USA dopo giugno per il trasferimento U20 |
| `OLC08_01_Pannelli_Verificati_20261101.zip`, `OLC07_Calendario_Risultati_20261101.zip` e `EU_Original39_RH50_Checkpoint_20261031.zip` | Ricostruzione dei gruppi europei a cui il modello TR U19 aggancia i propri cluster |

Predisporre `u55_data/captures` secondo U55. Estrarre in `u55_data/u19` i file Python e `results/CONTEXT_FITS.json`, `results/fits/TR_2026/PREDICTIONS.pkl`, `sources/parents/*/EU_CLOSE.pkl` e `sources/parents/*/EU_CLUSTERS.csv` dall'archivio del codice U19. Conservare i percorsi dell'archivio. Estrarre i modelli `results/fits/TR_2026/` in `u55_data/u19/rebuild` dall'archivio dei modelli TR. I due sottoalberi con i prezzi EU e `frontier_helpers.py` in `u55_data/u19/rebuild` seguono i percorsi indicati in U55.

Eseguire dalla radice del replay con Python 3.12, pandas 2.2.3, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 e XGBoost 3.1.1 CPU. Sostituire `Test` con il percorso del clone.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B Test/research/perseo_20261124/u59/rank59.py \
  --u19-data PERSEO_U19_DATI_COMPLETI.zip \
  --olc108 OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip \
  --output tr_rank --verify-prefix
python -B Test/research/perseo_20261124/u59/run59.py \
  --rank tr_rank --captures u55_data/captures --output tr_replay
(cd Test/research/perseo_20261124/u59 && sha256sum -c RISULTATI.sha256)
```

`CONTI.csv` riporta rendimento cumulato e drawdown in frazione. `CICLI_CONCLUSI` termina alla prima apertura di novembre, traslata di una seduta negli stress con ritardo. `ESECUZIONE.csv` distingue acquisto effettivo nel motore e quantità rimasta dopo gli stop. `NAV.csv` è normalizzato alla prima apertura di luglio. L'audit delle quotazioni di HYCN documenta la conferma dei tre stop su una seconda fonte.
