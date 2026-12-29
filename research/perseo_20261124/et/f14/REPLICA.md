# Replica di F14

L'archivio privato `Perseo_F14.zip` nella cartella ETF contiene le simulazioni, il grafico, il piano, i risultati aggregati e il codice. Dopo l'estrazione in una cartella nuova controllare gli elementi consegnati.

```bash
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c f14/privati.sha256
```

- sim14 contiene per ogni mercato e gruppo gli archivi fit. h è l'indice dell'apertura di decisione. s è la semilarghezza della fascia, state lo stato osservato, x le variabili binarie, n e ultimo il numero di etichette e l'ultimo estremo maturo. In p le memorie sono uniforme, temporale, locale e combinata. In pred le quattro probabilità di ribasso, lateralità, rimbalzo e rialzo precedono le tre probabilità di perdita di Z, rialzo forte di H e rendimento non positivo di I. Scelta e mse raggruppano le prime quattro classi. I diari contengono anche esiti successivi esclusi dai selettori. Il filtro conserva le maschere, i punteggi e le prime due alternative per gruppo.
- sim14 e sim14b mantengono piani, voti, ordini e curve rispettivamente della prova e del supplemento. Una chiave come `lungo_FULL_c1_P` identifica periodo, paniere, esecuzione e regola. Gli indici degli strumenti si riferiscono all'ordine di F08. La mappa dei gruppi è G in criteri.py. Aprire gli archivi NPZ senza pickle.

## Da zero con gli archivi storici

Usare una copia della sola cartella f14 in una directory nuova. A indica la cartella degli archivi privati in [archivi.sha256](archivi.sha256). Oltre alla [catena F13](../f13/REPLICA.md), F13 fornisce J, K e Z. Il calcolo utilizza W17 per gli universi, F06 per i piani e le distanze, F07 per i conti H e I, F08 per le barre, F11 e F12 per i controlli. Alcuni archivi intermedi sono ripristinati soltanto per verificare le impronte delle dipendenze. Non sostituire le serie congelate con scaricamenti aggiornati. Ambiente di calcolo Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8. Le verifiche numeriche richiedono le asserzioni attive.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
BASE="$PWD"
(cd "$A" && sha256sum -c "$BASE/f14/archivi.sha256")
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
unzip -q "$A/Perseo_F11.zip" 'f11/privati.sha256' 'sim11*/*'
unzip -q "$A/Perseo_F11_stime.zip" 'sim11/*'
sha256sum --quiet -c f11/privati.sha256
unzip -q "$A/Perseo_F12.zip" 'f12/privati.sha256' 'sim12*/*'
sha256sum --quiet -c f12/privati.sha256
unzip -q "$A/Perseo_F13.zip" 'f13/privati.sha256' 'sim13*/*'
sha256sum --quiet -c f13/privati.sha256
mkdir -p sim14 sim14b ris/{risultati,passivo,sintesi,audit,verifica_conto/passivo,revisione}
python3 -B f14/segnali.py sim3 sim13r sim14
python3 -B f14/revisione/verifica.py sim3 sim13r sim14 ris/revisione
python3 -B f14/occasioni.py tmp8/data sim8 sim13r sim14
for m in TR USA EU
do
  python3 -B f14/conto.py orig sim3 sim8 sim13r sim14 "$m"
  python3 -B f14/passivo.py orig sim3 sim8 sim13r sim14b "$m" sim14
done
python3 -B f14/verifica_conto/collaudo.py > ris/verifica_conto/collaudo.txt
python3 -B f14/verifica_conto/verifica.py orig sim8 sim13r sim14 ris/verifica_conto TR USA EU
python3 -B f14/verifica_conto/quote.py orig sim8 sim13r sim14b ris/verifica_conto/passivo sim3 sim14 TR USA EU
python3 -B f14/analisi.py sim3 sim11 sim12 sim13r sim14 ris/risultati
python3 -B f14/analisi.py sim3 sim11 sim12 sim13r sim14b ris/passivo sim14
python3 -B f14/diagnosi.py sim3 sim14 ris/risultati ris/passivo ris/sintesi
python3 -B f14/riscontro.py tmp8/data sim8 sim3 sim13r sim14 sim14b ris/sintesi ris/audit
python3 -B f14/grafico.py ris/sintesi sim3 sim12 sim14 sim13r sim14b ris/Perseo_F14_log.png
for d in risultati passivo sintesi audit
do
  diff -qr "f14/$d" "ris/$d"
done
find ris/revisione ris/verifica_conto -type f | while read -r f
do
  cmp "$f" "f14/${f#ris/}"
done
```

Il comando di replica richiede Bash. Il riscontro supplementare quote.py usa verifica.py dalla stessa cartella. Per confronti tra ambienti verificare scelte, sequenze di movimenti e valori numerici. Piattaforme diverse possono cambiare gli ultimi decimali, i caratteri del grafico e i byte dei contenitori compressi. Tutte le impronte in privati.sha256 riguardano il materiale distribuito.
