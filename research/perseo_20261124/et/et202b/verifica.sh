#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
for s in diagnosi trasmissione controlli revisore; do python "et202b/$s.py"; done
python et202b/aggiorna.py --test
sha256sum --quiet -c et202b/RISULTATI.txt
python et202b/rapporto.py
sha256sum --quiet -c et202b/RAPPORTO.txt
echo 'Replica ET202B verificata'
