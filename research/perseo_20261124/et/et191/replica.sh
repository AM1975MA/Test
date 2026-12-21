#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et191/INPUT.txt
if [ ! -f et191/filtri190.csv ]; then gzip -dc et191/filtri190.csv.gz >et191/filtri190.csv; fi
python et191/indici.py
python et191/revisione/calcola.py
python et191/revisione/blocchi.py
python et191/verifica.py
python et191/rapporto.py
