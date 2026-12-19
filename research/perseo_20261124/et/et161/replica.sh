#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
if [[ "${1:-score}" == full ]]; then
 sha256sum --quiet -c et161/inputs.sha256
 python et161/fit.py
 python et161/check.py
fi
sha256sum --quiet -c et161/locked.sha256
python et161/score.py
python et161/diagnosis.py
python et161/decompose.py
python et161/view.py
sha256sum --quiet -c et161/outputs.sha256
