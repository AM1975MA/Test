#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et193/INPUT.txt
if [ "${1:-}" = "--ordini" ]; then python -B et193/esegui.py; fi
for f in analisi bande episodi verifica rapporto; do python -B et193/$f.py; done
if test -f et193/SHA256SUMS; then sha256sum --quiet -c et193/SHA256SUMS; fi
