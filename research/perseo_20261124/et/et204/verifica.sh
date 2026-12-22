#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
for s in attribuzione verifica_pesi revisore; do python "et204/$s.py"; done
sha256sum --quiet -c et204/RISULTATI.txt
python et204/rapporto.py
sha256sum --quiet -c et204/RAPPORTO.txt
echo 'Replica ET204 verificata'
