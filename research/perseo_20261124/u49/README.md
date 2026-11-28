# Riproduzione U49

`RAPPORTO_PERSEO_U49.md` riporta esiti e limiti. Il protocollo e la sua impronta sono in `PROTOCOLLO.md` e `PROTOCOLLO.sha256`. Per rieseguire occorrono gli input della ricerca U48, gli archivi U45, U46, U47 e U48 estratti come cartelle sorelle e `review_src` ricostruita seguendo le istruzioni precedenti. Il commit U48 di riferimento è `a0bdb4a7b3ba14d946f7ea57a65c9498ccd5b120` in `AM1975MA/Test`.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python u49_quando_cambiare/run49.py
python u49_quando_cambiare/analyze49.py
```

| File | Contenuto |
|---|---|
| `CONTI.csv`, `NAV.csv` | Conti integrali, per anno, sottoperiodi e curve di apertura |
| `OPPORTUNITA.csv`, `RAMI.csv`, `MARGINE_ORACLE.csv` | Opportunità, alternative appaiate con costo e margine diagnostico |
| `PREVISIONI.csv`, `METRICHE.csv`, `COPERTURA.csv` | Previsioni cronologiche, qualità di probabilità e copertura per paniere |
| `SINTESI_PLACEBO.csv`, `INTERVALLI_*.csv` | Controlli sulle date casuali e intervalli appaiati corretti per confronti multipli |
| `QA_CAUSALE.json`, `QA_FINALE.json` | Verifica dei dati futuri e delle curve, omissione dell'episodio migliore |

Le colonne economiche sono frazioni. Un delta positivo di MaxDD indica un drawdown inferiore. Piani e mesi con target modificato sono distinti. Il target modificato non certifica l'esecuzione, che resta vincolata dalle quotazioni del motore. Ordini, spese e perdita a 21 sedute si riferiscono al conto integrale e sono riportati anche nelle righe dei sottoperiodi. Verificare l'archivio estratto con `sha256sum -c MANIFEST_SHA256.txt`.
