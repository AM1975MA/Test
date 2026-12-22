#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
for s in aprile effetti verifica_shock revisore; do python "et205/$s.py"; done
sha256sum --quiet -c et205/RISULTATI.txt
python et205/rapporto.py
sha256sum --quiet -c et205/RAPPORTO.txt
echo 'Replica ET205 verificata'
