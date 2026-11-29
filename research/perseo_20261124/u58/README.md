# Perseo U58

- [Rapporto](RAPPORTO_PERSEO_U58.md)
- [Protocollo della protezione e delle composizioni](PROTOCOLLO.md)
- [Protocollo della revisione settimanale](PROTOCOLLO_SETTIMANALE.md)

## Riproduzione

Usare l'albero di input di [U57](../u57/README.md) dalla radice del replay. Per il segmento europeo aggiungere i tre ZIP OLC100 sotto `u55_data/captures` e il sorgente V6 in `u55_data/u19/sources` come da [U56](../u56/RAPPORTO_PERSEO_U56.md). I punteggi di luglio–ottobre provengono dal CSV U55 versionato. Il CSV delle quotazioni di novembre deve avere l'impronta U56. Per la revisione settimanale e il pilota delle composizioni servono inoltre `u48_ranking`, `u51_ranking_integrale/results/SCELTE.csv` e `u51_ranking_integrale/results/PREVISIONI.csv` estratti dagli archivi [U48](../u48/README.md) e [U51](../u51/README.md). Dalla radice del replay, sostituire `Test` con il percorso della checkout.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B Test/research/perseo_20261124/u58/run58.py \
  --input PERSEO_U56_OHLC_20261102_20261126.csv --output u58_protezione
python -B Test/research/perseo_20261124/u58/weekly58.py --output u58_settimanale
python -B Test/research/perseo_20261124/u58/summarize58.py \
  --protection u58_protezione --weekly u58_settimanale --output u58_incertezza
```

Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 e XGBoost 3.1.1 CPU. Il replay U56 importa il codice U55, che dichiara la dipendenza XGBoost anche con punteggi già calcolati.

Il pilota usa gli ZIP `2025q2`–`2026q2` di [SEC N-PORT](https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets) e il file SEC [company_tickers_mf.json](https://www.sec.gov/files/company_tickers_mf.json) rinominato `funds.json`. Il mapping via CUSIP usa [OpenFIGI](https://www.openfigi.com/api/documentation) e trova solo associazioni univoche al ticker USA. Le chiusure rettificate provengono da Yahoo Finance. La cache e i prezzi restano input locali. Le date di composizione, pubblicazione e gli identificativi accettati sono nei risultati.

```sh
python -B Test/research/perseo_20261124/u58/holdings58.py \
  --sec sec_inputs --quotes stock_quotes --output u58_holdings
(cd Test/research/perseo_20261124/u58 && sha256sum -c RISULTATI.sha256)
```

| Risultati | Contenuto |
|---|---|
| `CONTI.csv.gz`, `NAV_*.csv.gz`, `SEGNALE.csv.gz` | Conti, patrimonio alle aperture, esposizione e sottostante della regola di protezione |
| `CONTI_SETTIMANALI.csv`, `CONTROLLI_SETTIMANALI.csv`, `NAV_SETTIMANALI.csv.gz` | Conti, controlli intramese e patrimonio a fine ciclo |
| `INCERTEZZA_*.csv` | Bootstrap sincronizzato per blocchi di sei mesi, intervalli simultanei e sensibilità senza i tre mesi più favorevoli |
| `COPERTURA_HOLDINGS_USA.csv`, `SCELTE_HOLDINGS_USA.csv`, `SEGNI_COMPONENTI_USA.csv`, `QA_HOLDINGS.json` | Depositi SEC usati, copertura dei componenti, esito lordo appaiato, segno del rendimento e tracciabilità |

I rendimenti nelle tabelle sono in frazioni. I confronti sulle composizioni usano rendimenti relativi logaritmici U51, calcolati tra l'apertura della decisione e la successiva apertura mensile. Il benchmark si elide nella differenza tra i due ETF. Il pilota non ricostruisce le transazioni di portafoglio.
