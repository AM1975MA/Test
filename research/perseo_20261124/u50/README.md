# Riproduzione U50

Il [rapporto](RAPPORTO_PERSEO_U50.md) riporta esiti e limiti. Il [protocollo principale](PROTOCOLLO.md) descrive il replay, il [protocollo sulla stabilità](PROTOCOLLO_STABILITA.md) richiede una seconda finestra di conferma e il [protocollo a due stadi](PROTOCOLLO_DUE_STADI.md) separa ranking e decisione economica. Le impronte dei tre documenti sono incluse.

Ricostruire gli input U49 come descritto nel [README U49](../u49/README.md). Estrarre il pacchetto U49 con il suo `results/RAMI.csv` e il pacchetto U50 nella stessa radice di lavoro. Lasciare le cartelle `review_src`, `u45_panieri`, `u46_causale`, `u47_robustezza` e `u48_ranking` allo stesso livello. Il commit da cui parte U50 è `50a9d482019b9924479cc205aeaf1a6f755aa851` in `AM1975MA/Test`.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python u50_conferma_intermercato/run50.py
python u50_conferma_intermercato/analyze50.py
python u50_conferma_intermercato/run50.py --stabile
python u50_conferma_intermercato/analyze50.py --stabile
python u50_conferma_intermercato/run50.py --due-stadi
python u50_conferma_intermercato/analyze50.py --due-stadi
```

| File | Contenuto |
|---|---|
| `CONTI.csv`, `NAV.csv` | Conti per anno e sottoperiodi, conti integrali e curve di apertura |
| `CANDIDATI.csv`, `CORRISPONDENTI.csv`, `COPERTURA.csv` | Alternative U49 e conferme con timestamp, identità e correlazioni |
| `PREVISIONI.csv`, `SINTESI_PREVISIONI.csv` | Previsioni cronologiche, classifiche, probabilità di perdita relativa, vantaggio dei candidati e quota di margine stimata dagli oracle |
| `INTERVALLI_RANK.csv`, `INTERVALLI_CONTO.csv` | Intervalli appaiati simultanei per ranking e conto |
| `QA_CAUSALE.json`, `QA_FINALE.json` | Verifiche delle date, maturità, conti e rami storici |

Margini, rendimenti e drawdown sono frazioni. Il vantaggio di un candidato è la differenza di log-patrimonio prodotta da un intervento fino alla rotazione successiva. `timing_oracle_selected` è la quota del margine teorico dei quattro candidati che sarebbe catturabile scegliendo a posteriori quando usare il candidato proposto. Questo indicatore usa esclusivamente le date con fit disponibile e una soglia di 25 punti base. `timing_oracle_native` applica lo stesso calcolo all'alternativa nativa. Le percentuali non rappresentano guadagni cumulativi del conto. Verificare il pacchetto estratto con `sha256sum -c MANIFEST_SHA256.txt` dalla radice dell'archivio.
