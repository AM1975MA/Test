# Perseo U56 · Estensione europea fino al 26 novembre

29 novembre 2026

**U44 resta il riferimento europeo.** L'estensione U56 aggiunge dieci sedute di valutazione rispetto a U55. U44 e U53 restano identiche in tutti e quattro gli scenari. Tra le aperture del 12 e del 26 novembre non ci sono nuovi stop o rientri. Sull'intera finestra rimangono due rientri non ammissibili per U53 e zero sostituzioni.

## Risultati dal 1º luglio al 26 novembre 2026

| Scenario | Rendimento cumulato U44 e U53 | MaxDD alle aperture U44 e U53 |
|---|---:|---:|
| 15 pb per lato | −6,95% | −16,46% |
| 30 pb per lato | −8,35% | −16,86% |
| 15 pb con una seduta di ritardo | −9,86% | −16,51% |
| Stress combinato | −11,89% | −17,11% |

Lo scenario ordinario perde 9,60% tra le due aperture del 12 e del 26 novembre. La differenza U53 meno U44 resta zero. Il patrimonio fino alla prima apertura di raccordo coincide esattamente con U55 nelle 776 osservazioni di scenario. Il nuovo segmento conserva le precedenti regole di stop, ammissibilità e costo.

## Fonte e raccordo

Stock Analysis fornisce i prezzi per gli stessi 165 strumenti e le serie macro SPY, HYG e IEF. Il 26 novembre è l'ultima seduta con copertura completa del catalogo nella fonte usata. Per il 27 novembre quattro serie sono ancora ferme al 26. Per novembre si usa l'ultima graduatoria LOCAL U19 di U55, del 30 ottobre. La finestra precede il nuovo segnale di fine novembre.

I prezzi sono raccordati su nove sedute dal 2 al 12 novembre. Per LYXIB.MC lo scarto sul periodo di confronto esteso supera lo 0,2% e le ultime quattro chiusure identificano un fattore stabile. Per E40.PA la fonte aggiornata applica un fattore di rettifica diverso prima del 12 novembre, mentre le chiusure grezze combaciano entro lo 0,04% dopo allineamento. La scala si raccorda alla chiusura del 12. Le quotazioni archiviate fino al 12 restano intatte. La tabella [RACCORDO_NOVEMBRE.csv](results/RACCORDO_NOVEMBRE.csv) documenta coefficienti e scarti per ogni strumento.

Il controllo del rischio globale usa le chiusure USA precedenti all'apertura europea. Il limite d'esposizione scende al 94,5% dal 20 novembre. La regola V6, ricalcolata sugli stessi strumenti e sul piano in vigore, lascia la quota residua in liquidità. [RISCHIO_NOVEMBRE.csv](results/RISCHIO_NOVEMBRE.csv)

## Riproduzione

Preparare l'albero [U55](../u55/README.md), compreso `u55_data/u19/sources/eu_original_retest_20261031/work/V6_PORT_SOURCE.py` dall'archivio del codice U19. Il file di ingresso `PERSEO_U56_OHLC_20261102_20261126.csv` contiene il raccordo e le barre di novembre usate nel replay. Le tre serie USA includono la chiusura del 27 novembre, esclusa dai calcoli europei perché posteriore alla finestra. L'impronta SHA-256 è `8c9c72d8eb704e6d74fc8fa8ae6a664d6d7c00df6f1eeb6cfec6b1e83f67aa90`.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B Test/research/perseo_20261124/u56/replay56.py \
  --input PERSEO_U56_OHLC_20261102_20261126.csv \
  --u55-code Test/research/perseo_20261124/u55 \
  --output Test/research/perseo_20261124/u56/results
(cd Test/research/perseo_20261124/u56 && sha256sum -c RISULTATI.sha256)
```

Il [controllo finale](results/QA_REPLAY.json) riporta otto conti, parità delle curve storiche e zero esiti appaiati maturi. Il risultato mantiene la decisione U55. L'effetto economico del cambio di destinazione U53 richiede nuovi rientri ammissibili.
