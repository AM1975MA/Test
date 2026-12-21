#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et192/INPUT.txt
if [ "${1:-}" = "--ordini" ]; then python -B et192/esegui.py; fi
python -B et192/analisi.py
python -B et192/bande.py
python -B et192/mesi.py
python -B et192/verifica.py
python -B et192/rapporto.py
if test -f et192/SHA256SUMS; then sha256sum --quiet -c et192/SHA256SUMS; fi
