#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
for s in analisi revisore diagnosi; do python et202/$s.py; done
sha256sum --quiet -c et202/RISULTATI.txt
python et202/rapporto.py
sha256sum --quiet -c et202/RAPPORTO.txt
echo 'Replica ET202A verificata'
