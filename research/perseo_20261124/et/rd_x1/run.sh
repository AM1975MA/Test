#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ -d out ] || [ -d privati ]; then echo "Eseguire da una cartella nuova con la sola directory x1"; exit 1; fi
bash x1/input.sh "${1:?Indicare la cartella con gli archivi originali}"
python3 x1/rumore.py
python3 x1/simula.py base
python3 x1/simula.py prova
python3 x1/rumore2.py
python3 x1/rumore_y.py
python3 x1/replica21.py
python3 x1/simula_y.py
python3 x1/analisi.py
python3 x1/uscita.py
python3 x1/lati.py
python3 x1/qualita.py
python3 x1/avvio.py
python3 x1/avvio_tr.py
python3 x1/incrocio.py
python3 x1/rapporto.py
