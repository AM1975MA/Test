#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
if [[ "${1:-score}" == full ]]; then
 sha256sum --quiet -c et159/inputs.sha256
 python et159/fit.py
fi
sha256sum --quiet -c et159/locked.sha256
python et159/score.py
python et159/stability.py
python et159/view.py
sha256sum --quiet -c et159/outputs.sha256
if [[ "${1:-score}" == full ]]; then python et159/check.py; fi
