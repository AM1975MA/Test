# Riproduzione U48

Il rapporto è in `RAPPORTO_PERSEO_U48.md`. `PROTOCOLLO.md` riguarda la frequenza di addestramento. `PROTOCOLLO_TOP10.md` riguarda i confronti diretti all'interno della rosa e precede il secondo test. Gli input sono gli stessi della campagna U47. Servono `review_src`, gli archivi U45 e U46 estratti e il codice U47 estratto nella cartella sorella `u47_robustezza`. I README degli archivi precedenti descrivono il ripristino. Il commit U47 di riferimento è `90621fcc563e3b99d5b8fb1524049b7f03f2ec14` in `AM1975MA/Test`.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python u48_ranking/run48.py
python u48_ranking/analyze48.py
python u48_ranking/top48.py
python u48_ranking/analyze_top48.py
```

| File | Contenuto |
|---|---|
| `FIT.csv`, `TOP10_FIT.csv`, `QA_TEMPORALE.json` | Maturità delle etichette, numero di esempi e verifica dell'invarianza al taglio |
| `QUALITA.csv`, `QUALITA_SINTESI.csv`, `TOP10_QUALITA.csv`, `TOP10_SINTESI.csv` | Misure del ranking per data e aggregato |
| `CALENDARIO_PREDITTIVO_COMUNE.csv` | Misure limitate ai mesi condivisi da tutti e tre i panieri |
| `PUNTEGGI.csv`, `COPERTURA.csv` | Previsioni per titolo del primo test e ragioni di esclusione |
| `SCELTE.csv`, `TOP10_AZIONI.csv`, `APPAIATI.csv`, `SCELTA_ECONOMICA.csv` | Scelte, rami dello stesso stato e controlli sulle stesse date |
| `CONTI.csv`, `NAV.csv`, `TOP10_CONTI.csv`, `TOP10_NAV.csv` | Conti completi, sottoperiodi, anni e curve di apertura |
| `INTERVALLI_*.csv`, `TOP10_INTERVALLI_*.csv` | Intervalli appaiati e simultanei sulle famiglie di confronto |
| `QA_FINALE.json`, `TOP10_QA.json` | Controlli contabili e verifiche sulle curve |

I punteggi e i rendimenti nelle tabelle sono frazioni. Il delta positivo del MaxDD indica meno perdita nel peggior drawdown. Statistiche di ordini e spese sono calcolate sul conto integrale. L'integrità si verifica con `sha256sum -c MANIFEST_SHA256.txt` dalla cartella estratta.
