#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
for s in analisi revisore operativa vista; do python et201/$s.py; done
sha256sum --quiet -c et201/RISULTATI.txt
echo 'Replica ET201 verificata'
