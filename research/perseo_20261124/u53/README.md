# Riproduzione U53

Il [rapporto](RAPPORTO_PERSEO_U53.md) contiene la decisione e i confronti U51, U52 e U53. Il [protocollo](PROTOCOLLO.md) descrive le regole della prova. La simulazione usa le fonti già archiviate e il motore U44 verificato in U52.

Preparare la radice del replay come indicato nei README di [U48](../u48/README.md), [U51](../u51/README.md) e [U52](../u52/README.md). Conservare le curve U52 in `u52_conferma_coppia/results/NAV.csv` per la verifica dei riferimenti. Estrarre l'archivio U53 nella stessa radice.

```sh
tar -xJf PERSEO_U53_RIENTRO_20261129.tar.xz
(cd u53_rientro && sha256sum -c MANIFEST_SHA256.txt)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python u53_rientro/run53.py
python u53_rientro/analyze53.py
```

| File | Contenuto |
|---|---|
| `CONTI.csv`, `NAV.csv` | Conti integrali, sottoperiodi, anni, curve a apertura ed esposizioni medie |
| `COPERTURA.csv`, `APPLICAZIONI.csv` | Ammissibilità e azioni applicate nella traiettoria continua |
| `EVENTI.csv`, `ROSA.csv` | Esiti appaiati a 5 e 21 sedute, placebo, oracle e alternative |
| `SINTESI_EVENTI.csv`, `SINTESI_COPERTURA.csv` | Dimensione del campione e confronti per evento |
| `INTERVALLI_CONTO.csv`, `INTERVALLI_EVENTI.csv`, `CONCENTRAZIONE.csv` | Intervalli su blocchi da sei mesi, omissione dei differenziali favorevoli |
| `QA.json`, `QA_FINALE.json` | Parità dei riferimenti, verifiche causa-effetto e riconciliazione contabile |

I valori economici sono frazioni. Il Δ MaxDD positivo indica meno perdita. Le medie evento pesano ogni rientro allo stesso modo. Gli intervalli appaiati usano la media per mese e preservano i blocchi di sei mesi. Le variazioni del CAGR senza i tre mesi migliori azzerano i corrispondenti differenziali del conto. `planned` conta gli eventi ammissibili nel controllo U44. `adopted` conta i casi in cui la politica trova lo stesso stop e la quota è disponibile anche nel conto alternativo. Le posizioni virtuali di cash seguono il saldo monetario del conto U44.

[Pacchetto completo](PERSEO_U53_RIENTRO_20261129.tar.xz) · [Impronta dell'archivio](SHA256SUMS)
