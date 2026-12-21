#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ "${1:-}" = "--origine" ]; then
 sha256sum --quiet -c et194/ORIGINE.txt
 python -B et194/estrai.py
fi
sha256sum --quiet -c et194/INPUT.txt
for f in confronto attribuzione insieme rischio verifica rapporto; do python -B et194/$f.py; done
if [ -f et194/SHA256SUMS ]; then sha256sum --quiet -c et194/SHA256SUMS; fi
