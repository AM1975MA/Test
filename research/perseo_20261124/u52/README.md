# Riproduzione U52

Il [rapporto](RAPPORTO_PERSEO_U52.md) documenta la decisione su U44. Il [protocollo](PROTOCOLLO.md) è fissato prima dei replay ed è accompagnato dalla sua impronta. Il pacchetto contiene i 72 conti, le previsioni, tutte le alternative appaiate e il codice.

Ripristinare gli input e il motore U51 indicati nel [README U51](../u51/README.md) e conservare l'archivio U51 estratto. Servono `u51_ranking_integrale/results/QUALITA.csv` e `NAV.csv` per riprodurre esattamente date e curve di controllo della prova precedente. Estrarre il pacchetto U52 nella stessa radice. Il commit U51 di partenza è `66e62780e71b711e70a956308d00a180732facf6` in `AM1975MA/Test`.

```sh
sha256sum -c MANIFEST_SHA256.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python u52_conferma_coppia/run52.py
python u52_conferma_coppia/analyze52.py
```

| File | Contenuto |
|---|---|
| `CONTI.csv`, `NAV.csv`, `MESI_CONTO.csv` | Conti integrali, per anno e sottoperiodo, curve normalizzate a apertura e rendimenti mensili |
| `SCELTE_A.csv`, `PRIMA_DI_U51.csv` | Date, fonte e scelta di A, diagnosi della finestra precedente al fit U51 |
| `RAMI.csv`, `ORACLE.csv`, `SINTESI_ORACLE.csv` | Alternative economiche appaiate e margine a posteriori con A fisso o libero |
| `PREVISIONI.csv`, `SINTESI_PREVISIONI.csv` | Proposta prima del filtro, previsione, ultimo esito maturato, accettazione e ramo realizzato |
| `INTERVALLI_CONTO.csv`, `INTERVALLI_PREVISIONI.csv`, `CONCENTRAZIONE.csv` | Intervalli simultanei e diagnosi che azzera uno o tre differenziali mensili favorevoli |
| `QA_CAUSALE.json`, `QA_FINALE.json` | Parità U44 e U51, verifica futura, conti e riconciliazione |

Le colonne economiche sono frazioni. Un Δ MaxDD positivo indica una perdita massima inferiore. Gli intervalli di conto misurano il vantaggio logaritmico annualizzato. I rami misurano la differenza di log-patrimonio sulle alternative fino al prossimo ordine mensile. `planned` e `adopted` contano i mesi del piano totale del ramo a partire dal conto U44 e possono includere i cambi di A locale. `accepted` indica invece una decisione del modello di coppia rispetto ad A locale.
