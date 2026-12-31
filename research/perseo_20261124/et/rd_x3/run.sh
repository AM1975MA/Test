#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for d in out privati sim8 sim13r fonte orig; do
    if [[ -e "$d" ]]; then echo "Avvia il test in una directory nuova contenente solo x3" >&2; exit 2; fi
done
python3 x3/rumore.py
python3 x3/rumore_diretto.py
python3 x3/rumore_storico.py
bash x3/prepara.sh "${1:?Indicare la directory dei sei archivi}"
python3 x3/dati.py
python3 x3/valuta.py
python3 x3/calendario.py
if [[ -f out/via.ok ]]; then
    python3 x3/genera_motore.py
    python3 x3/conto.py
fi
python3 x3/diagnosi.py
python3 x3/stabilita.py
python3 x3/diretto.py
python3 x3/locale_b.py
python3 x3/storia.py
python3 x3/storico.py
