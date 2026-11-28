# Riproduzione Perseo U46

La nuova strategia legge esclusivamente matrici di date e prezzi del paniere. `replay44_full.py` ricalcola i riferimenti U38 e U44 separatamente dal motore U46. `universe.py` costruisce gli indici e le feature, `forecast.py` esegue i fit cronologici, `portfolio.py` produce i piani e `run46.py` genera i conti e gli audit. `analyze46.py` calcola gli intervalli su blocchi sincronizzati e le previsioni appaiate.

## Input

Estrarre il pacchetto in una cartella che contenga `review_src` e `u45_panieri`. Il checkpoint e gli input per il replay U44 sono quelli elencati nel README di U45. Preparare inoltre i tre estratti storici U19 come segue.

| Archivio | Percorsi da estrarre dentro `review_src/u19_raw` |
|---|---|
| `PERSEO_U19_DATI_COMPLETI.zip` | `data/TR1846_OHLCV.npz` e `data/TR1846_CLASSIFICATION.csv` |
| `PERSEO_U19_CODICE_RISULTATI.zip` | `sources/OLC104_20261114/data/EU165_ORIGINAL_STATE.npz` e `sources/OLC104_20261114/data/USA149_ORIGINAL_STATE.npz` |

Gli input U19 sono identificati da `INPUT_SHA256.json`. La prova è stata eseguita con Python 3.12.14, pandas 2.2.3, NumPy 2.3.5, SciPy 1.17.0 e scikit-learn 1.8.0. I dati precedenti al 2020 servono per warm-up. Nei piani U46, cash è saldo del conto. Il loader Europa estrae le 165 colonne negoziabili anteposte alle colonne contabili dello schema U19.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python u46_causale/replay44_full.py
python u46_causale/run46.py
python u46_causale/analyze46.py
python u46_causale/check_allocation.py
python u46_causale/plot46.py  # matplotlib 3.10.8
```

## Verifiche e tabelle

| File | Contenuto |
|---|---|
| `SINTESI.csv` | Risultati integrali, per epoca e per anno. Ordini, costi ed esposizioni nelle righe U46 si riferiscono al conto integrale. |
| `NAV.csv`, `ESPOSIZIONE.csv`, `ORDINI.csv` | Curve a apertura, posizioni aggregate, esposizione e riconciliazione degli ordini. |
| `PIANI.csv`, `APERTURE_MANCANTI.csv` | Decisioni, data del taglio informativo e aperture ineseguibili. |
| `RIFERIMENTO.csv`, `QA.json` | Copertura, costruzione del riferimento, attivazione dei fit e prove di invarianza. |
| `COMPETENZA.csv`, `SINTESI_PREVISIONI.csv`, `PREVISIONI_TOP2.csv`, `FIT.csv` | Metriche predittive, avvio e ultimo esito maturato, selezioni ex ante e risultati. |
| `APPAIATI.csv`, `APPAIATI_PREVISIONI.csv` | Vantaggi appaiati, blocchi sincronizzati di sei mesi e sensibilità ai tre mesi favorevoli. |
| `APPROFONDIMENTO_ALLOCAZIONE.csv` | Controlli con due aggiuntivi casuali, quattro con veto e passaggio condizionale da due a quattro. |
| `U38_INTERO_NAV.csv`, `U44_INTERO_NAV.csv` | Conti di riferimento sul periodo integrale. |
| `prima_esecuzione/` | Riepiloghi anteriori alla correzione del calendario, documentata in `NOTA_CALENDARI.md`. |

I calcoli di rischio e allocazione leggono sempre la chiusura precedente. Le esclusioni al momento dell'ordine dipendono dalla disponibilità dell'apertura. Il ritardo operativo sposta di una seduta gli stessi piani, mantenendo le decisioni congelate. Nella simulazione standard le metriche di periodo non includono la seduta finale come giornata operativa.

```sh
cd u46_causale
sha256sum -c PROTOCOLLO.sha256
sha256sum -c NOTA_CALENDARI.sha256
sha256sum -c PROTOCOLLO_ALLOCAZIONE.sha256
sha256sum -c MANIFEST_SHA256.txt
```

[U45, con il README degli input](https://chatgpt.com/library?file_id=libfile_fde3_f-35ed28ef8f7c8191ba61edcb4405792c_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Dati U19](https://chatgpt.com/library?file_id=libfile_fde3_f-2233b3f9f4fc8191b432bb56ec5d1a8d_549d1bce98388191a0aeb13709c4eff9&account_id=personal) · [Codice e input U19](https://chatgpt.com/library?file_id=libfile_fde3_f-02a507a3f2148191b0e869e191e834fa_549d1bce98388191a0aeb13709c4eff9&account_id=personal).
