#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c et150/inputs.sha256
python et150/model.py
python et150/eval150.py
python et150/summary.py
python et150/check.py
sha256sum --quiet -c et150/outputs.sha256
