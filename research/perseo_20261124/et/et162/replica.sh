#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
if [[ "${1:-score}" == full ]]; then
 sha256sum --quiet -c et162/inputs.sha256
 python et162/fit.py
fi
sha256sum --quiet -c et162/locked.sha256
python et162/score.py
if [[ "${1:-score}" == full ]]; then python et162/check.py; fi
sha256sum --quiet -c et162/outputs.sha256
