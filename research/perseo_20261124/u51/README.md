# Riproduzione U51

Il [rapporto](RAPPORTO_PERSEO_U51.md) contiene le sintesi. Il [protocollo principale](PROTOCOLLO.md) fissa la prova di ranking e conto. Il [protocollo sulle due posizioni](PROTOCOLLO_POSIZIONI.md) documenta i quattro controlli aggiunti dopo la prima esecuzione e prima di calcolarli.

Dalla radice degli input U48, predisposta come indicato nel [README U48](../u48/README.md), estrarre il pacchetto U51. Il replay usa gli archivi verificati U45 e U46, il codice U47 e le funzioni di analisi U48. Le fonti del ranking nativo sono quelle già archiviate per U44 e U48. Il commit di partenza del ramo è `a7f2bbe7340a675f09bd1ede80ad554a247e787e` in `AM1975MA/Test`.

```sh
sha256sum -c MANIFEST_SHA256.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python u51_ranking_integrale/run51.py
python u51_ranking_integrale/analyze51.py
```

| File | Contenuto |
|---|---|
| `PREVISIONI.csv`, `COPERTURA.csv` | Punteggi per ETF, cutoff, peso dello storico e date con fit |
| `QUALITA.csv`, `SINTESI_RANK.csv`, `INTERVALLI_RANK.csv`, `MARGINE_ORACLE_COMUNE.csv` | Qualità del primo ETF e della coppia, copertura delle scelte, intervalli e margine diagnostico |
| `CONTI.csv`, `NAV.csv`, `INTERVALLI_CONTO.csv` | Conti integrali e per anno, curve a apertura e intervalli appaiati |
| `SCELTE.csv`, `SINTESI_CAMBI.csv` | Scelte A e B rispetto al piano U44, ai due costi |
| `QA_CAUSALE.json`, `QA_FINALE.json`, `QA_PARITA_BRACCI.json` | Indipendenza dal futuro, riconciliazione del conto e riproduzione dei bracci principali dopo l'aggiunta dei controlli |

Le colonne economiche sono frazioni. Il differenziale di MaxDD positivo indica un drawdown meno profondo. `plans` conta i cambi proposti, `attempted` i mesi in cui il target alternativo è stato richiesto e `adopted` quelli in cui il conto ha avuto tutte le nuove posizioni previste almeno in una seduta della finestra. Ordini, costi e perdita a 21 sedute si riferiscono all'intero conto e si ripetono nelle righe dei sottoperiodi. Gli intervalli di conto misurano il vantaggio logaritmico annualizzato. Le statistiche di ranking misurano rendimenti relativi mensili e non incorporano i costi o gli stop del conto.
