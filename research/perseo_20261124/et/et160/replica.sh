#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
if [[ "${1:-score}" == full ]]; then
 sha256sum --quiet -c et160/inputs.sha256
 python et160/fit.py
fi
sha256sum --quiet -c et160/locked.sha256
python et160/score.py
python et160/robust.py
python et160/view.py
sha256sum --quiet -c et160/outputs.sha256
if [[ "${1:-score}" == full ]]; then python et160/check.py; fi
