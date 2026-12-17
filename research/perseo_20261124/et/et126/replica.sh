#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et126/inputs.sha256
if [ "${1:-}" = full ];then
    bash et126/costi/replica.sh
    python3 et126/exit/compare.py
fi
python3 et126/measure.py
python3 et126/rank.py
python3 et126/verify.py
sha256sum --quiet -c et126/outputs.sha256
