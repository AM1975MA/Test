#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
for s in diagnosi panieri sensibilita verifica_scelte revisore; do python "et203/$s.py"; done
sha256sum --quiet -c et203/RISULTATI.txt
python et203/rapporto.py
sha256sum --quiet -c et203/RAPPORTO.txt
echo 'Replica ET203 verificata'
