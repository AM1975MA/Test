# Riprodurre U89

Partire dal commit U88 `1008136f7e16cb5dcb211678a5d100ecdd3382cc`. Servono Python 3.12, pandas, NumPy e SciPy, più le dipendenze della ricostruzione nativa U47. Le istruzioni U87 verificano per SHA-256 i sette file di quotazione. La cache contiene le vere aperture e le chiusure archiviate dal progetto dal febbraio 2019. Le decisioni europee che cadono dopo una festività USA riutilizzano la graduatoria locale emessa il giorno prima. Ogni data di formazione delle graduatorie deve precedere l'ordine.

[Preparazione delle quotazioni](../u87_selezione/README.md) · [Prerequisiti del simulatore e nastri](../u88/flussi/RIPRODUZIONE.md) · [Replica storica di U75](../u87_esecuzione/RAPPORTO_STORIA.md)

Eseguire da questa directory con gli input e il workspace U47 predisposti. `fonti.preparation` controlla gli hash e ricostruisce i tre pannelli. Per il replay nativo predisporre le cache storiche di U88 con `motore.py prepare` e la coda TR con `coda_tr.py` come da documentazione precedente. Ogni file pickle intermedio è prodotto dal codice del progetto nel workspace locale.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
quote=/percorso/cache_quotazioni
native=/percorso/workspace_u47
inputs="$native/inputs"
ctx=/percorso/cache_contesti_u88
PYTHONPATH=../u87_selezione python -c 'from pathlib import Path; import sys,fonti; fonti.preparation(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())' "$inputs" "$quote"
python flussi.py "$quote" "$native" "$inputs" "$ctx"
python trasmissione.py "$quote"
python portafogli.py "$quote"
python scorte.py "$quote"
python trasmissione.py "$quote" --rendimento
python portafogli.py "$quote" --rendimento
python diagnosi.py "$quote"
python prefisso.py "$quote"
python pesi.py
for m in USA EU TR; do
  python pesi_nativi.py "$quote" "$native" "$inputs" "$ctx" "$m" || exit 1
done
```

Le coppie internazionali sono ribilanciate alle aperture osservate. Se uno dei titoli necessari non ha un prezzo eseguibile, l'intera istruzione attende la prima seduta comune. Le quantità sono frazionarie e la liquidità rende zero. I costi sono 15 o 30 punti base per lato, più una unità monetaria per ordine. La NAV è misurata prima degli ordini all'apertura. I conti alternativi iniziano con lo stesso capitale di U75 alla prima seduta del confronto. Fiscalità personale e spread effettivo del broker restano fuori dal modello. Il catalogo TR è quello storicamente ricostruito dal progetto.

Per il nastro internazionale, `PREFISSO.csv` verifica le previsioni del 1º ottobre 2024 dopo aver rimosso tutte le quotazioni successive alla seduta precedente. `VERIFICA_CONTI.csv` ricostruisce il saldo dagli ordini e dai prezzi in modo indipendente. Gli intervalli al 95% della differenza media mensile utilizzano 5.000 campionamenti circolari di blocchi di sei mesi. I mesi finali parziali contribuiscono al CAGR e al drawdown ma non alla differenza media per ciclo completo. I portafogli condividono parte di ETF e periodi.

Le verifiche native dei pesi congelano le proposte di base e il calendario della riserva U75, ricalcolano ordini, stop e rientri del nucleo sul conto modificato, poi compensano gli ordini per singolo ETF. Il controllo MOMENTO usa il segnale di U83 sulle stesse coppie coperte dai fattori. Il ritardo sposta il nastro delle scelte fissato a 15 punti base di una apertura. La verifica con il migliore mese omesso disabilita la ponderazione in quella sola rotazione e ricalcola l'intero conto.

Il controllo di novembre usa tre rilevazioni della risposta generale di mercato Massive all'endpoint `/v2/aggs/grouped/locale/us/market/stocks/{date}` con rettifica per split. Il CSV riporta le sole aperture necessarie per confrontare i due candidati. Il calcolo è un rendimento di prezzo senza dividendi, costi e stop. Il protocollo è stato fissato il 3 dicembre, successivamente a quelle rilevazioni. Le uscite EIA si ricostruiscono dal CSV di U88 con data di pubblicazione e collegamento al bollettino originario.
