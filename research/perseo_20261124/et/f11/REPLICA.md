# Replica di F11

## Archivio privato

Il pacchetto principale `Perseo_F11.zip` contiene il rapporto, il codice, i CSV di sintesi, il grafico e i percorsi dei conti. `Perseo_F11_stime.zip` conserva separatamente i 93 archivi di previsione mensili più voluminosi. Per leggere le sintesi basta il primo. Per controllare tutte le serie estrarre entrambi nella medesima cartella, quindi eseguire i tre controlli.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c STIME.sha256
sha256sum --quiet -c f11/privati.sha256
```

- `sim11` contiene stime, voti, previsioni, istruzioni, esiti, saldi alle aperture e movimenti simulati per 19 regole. Gli archivi di stima sono completati dal secondo pacchetto. Gli array score e coppie usano l'ordine mods in ranking.py. Gli identificativi di colonna sono quelli dell'area in F29.
- `sim11b` conserva la replica a calendario autonomo P1, E1, O1. `sim11c` contiene le interazioni QR, QD, QR63 e QD63. `sim11s` e `sim11bs` preservano le ripetizioni numeriche USA. I due gruppi di sensibilità non si sommano ai 9.984 conti riconciliati.
- Per i conti, la chiave unisce durata, composizione, scenario e regola, ad esempio `lungo_FULL_c1_Q`. Usare `numpy.load` con pickle disabilitato. I dati OHLC e gli storici a monte sono separati. La corrispondenza delle fonti è in [archivi.sha256](archivi.sha256).

## Calcolo da zero

In una cartella nuova usare solo la sottocartella `f11` del deposito o del pacchetto. Impostare A sul percorso assoluto dei nove archivi privati nella cartella ETF. EQ17 e F29 forniscono gli storici, W17 conserva le composizioni, F02 le previsioni precedenti, F06 i piani e i controlli di conto, F07 le curve H e I, F08 le stime originali e il pannello, F09 il controllo Z, F10 i piani e i conti J e G. Usare Bash, Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8 e asserzioni attive. Differenze di librerie possono incidere sul segno dei valori prossimi allo zero. La sensibilità è documentata in [SOGLIA.md](SOGLIA.md).

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
BASE="$PWD"
(cd "$A" && sha256sum -c "$BASE/f11/archivi.sha256")
mkdir -p tmp8/data sim8
unzip -q "$A/Perseo_F06.zip" -d orig
unzip -q "$A/Perseo_F07.zip" 'sim3/*'
unzip -q "$A/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*' -d tmp8/data
unzip -q "$A/Perseo_EQ17_dati.zip" 'conto_TR/assi.npz' 'conto_TR/barre.npz' -d tmp8/data
unzip -q "$A/Perseo_W17.zip" 'W17/privato/universo.csv' 'W17/privato/*/*ridge.npz' -d tmp8/data
unzip -q "$A/Perseo_F02.zip" 'F02/privato/pred*' 'F02/privati.sha256' -d tmp8/data
unzip -q "$A/Perseo_F08.zip" 'f08/mercato.py' 'f08/mercati.sha256' 'f08/privati.sha256' 'sim8/*' 'sim8c/*'
sha256sum --quiet -c f08/privati.sha256
python3 -B f08/mercato.py tmp8/data orig sim8
sha256sum --quiet -c f08/mercati.sha256
unzip -q "$A/Perseo_F09.zip" 'f09/privati.sha256' 'sim9/*' 'sim9b/*'
sha256sum --quiet -c f09/privati.sha256
unzip -q "$A/Perseo_F10.zip" 'f10/privati.sha256' 'sim10/*' 'sim10b/*'
sha256sum --quiet -c f10/privati.sha256
mkdir -p sim11 sim11b sim11c ris extra controlli revisione
python3 -B f11/ranking.py tmp8/data sim8 sim11
python3 -B f11/settimane.py tmp8/data sim3 sim10 sim11
for m in TR USA EU
do
  python3 -B f11/conto.py orig sim3 sim8 sim9 sim10 sim11 "$m"
  python3 -B f11/autonomo.py orig sim3 sim8 sim9 sim10 sim11 tmp8/data sim11b "$m"
  python3 -B f11/interazione.py orig sim3 sim8 sim11 sim11c "$m"
done
python3 -B f11/conto.py orig sim3 sim8 sim9 sim10 sim11 USA sim11s
python3 -B f11/autonomo.py orig sim3 sim8 sim9 sim10 sim11s tmp8/data sim11b USA sim11bs
python3 -B f11/verifica_conto/collaudo.py
python3 -B f11/verifica_conto/verifica.py orig sim8 sim11 controlli TR USA EU
python3 -B f11/verifica_memorie/verifica.py tmp8/data sim3 sim8 sim11 revisione TR USA EU
python3 -B f11/verifica_memorie/copertura.py sim11 revisione
python3 -B f11/verifica_memorie/soglia.py sim11 sim8 revisione
for f in f11/verifica_memorie/*.csv
do
  cmp "$f" "revisione/$(basename "$f")"
done
for f in f11/verifica_conto/*.csv
do
  cmp "$f" "controlli/$(basename "$f")"
done
python3 -B f11/verifica_extra.py orig sim8 sim10 sim11 sim11b sim11c ris
python3 -B f11/segnali.py sim11 ris
python3 -B f11/analisi.py sim3 sim9 sim10 sim11 ris
python3 -B f11/analisi.py sim3 sim9 sim10 sim11 extra sim11b sim11c
python3 -B f11/diagnosi.py sim11 sim11b sim11s sim11bs ris
python3 -B f11/grafico.py ris sim3 sim9 sim10 sim11 Perseo_F11_log.png
diff -qr f11/risultati ris
diff -qr f11/extra extra
```

Le elaborazioni per area possono essere eseguite separatamente. La verifica del conto per singola area produce gli stessi CSV per mercato. Una chiamata con tutte e tre le aree scrive anche un file aggiuntivo di totali. Le stime e le operazioni private restano identificabili tramite SHA-256. I byte dei contenitori compressi possono cambiare con librerie diverse. Per la ripetizione numerica confrontare calendari, sequenze, valori degli array e prospetti CSV.
