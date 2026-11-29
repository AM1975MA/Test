# Riproduzione U57

Il [rapporto](RAPPORTO_PERSEO_U57.md) confronta il consenso dei modelli di ETF Trader V2 applicato ai conti Perseo U44 e alla scelta del secondo ETF. Il [protocollo](PROTOCOLLO.md) definisce i tre bracci e i confronti appaiati.

Preparare la radice del replay come indicato in [U47](../u47/README.md), mantenendo `review_src`, `u45_panieri`, `u46_causale` e `u47_robustezza`. Estrarre gli archivi [U52](../u52/README.md) e [U50](../u50/README.md) nella stessa radice. Servono `u52_conferma_coppia/results/NAV.csv` e `u50_conferma_intermercato/results/CANDIDATI.csv`. Conservare `PERSEO_U19_CODICE_RISULTATI.zip` con SHA-256 `8b5548d2bc52e9fb95f561c1fd7d0b2251974007537a0f6be31e787f7e3e0baf`. Il runner legge direttamente dall'archivio i fit locali annuali e i loro metadati.

Eseguire dalla radice del replay indicando la posizione della checkout e dell'archivio U19.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B Test/research/perseo_20261124/u57/run57.py --u19 PERSEO_U19_CODICE_RISULTATI.zip
python -B Test/research/perseo_20261124/u57/analyze57.py
(cd Test/research/perseo_20261124/u57 && sha256sum -c PROTOCOLLO.sha256 && sha256sum -c RISULTATI.sha256)
```

| File in `results/` | Contenuto |
|---|---|
| `CONTI.csv`, `NAV.csv` | 48 conti e relative metriche per periodo |
| `OPPORTUNITA.csv`, `INTERVENTI.csv` | Condizioni osservate nei periodi difensivi e azioni applicate |
| `INTERVALLI_CONTO.csv`, `CONCENTRAZIONE.csv` | Incertezza sulle curve e sensibilità ai mesi più favorevoli |
| `SCELTE_B.csv`, `COMPONENTI_B.csv` | Scelte ed esiti per stato, punteggi dei candidati relativamente a B |
| `SINTESI_B.csv`, `INTERVALLI_B.csv` | Metriche economiche e intervalli appaiati |
| `FIT_FONTE.csv`, `QA_CONTI.json`, `QA_FINALE.json` | Maturità dei fit archiviati, parità e verifica finale |

Le grandezze economiche sono frazioni. Gli intervalli dei conti misurano differenze di rendimento logaritmico annualizzato. Gli intervalli per B usano medie per mese sul campione appaiato. I controlli dei mesi più favorevoli applicano un azzeramento contabile delle differenze di conto e, per B, escludono fino a tre episodi positivi.
