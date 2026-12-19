#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c et158/inputs.sha256
python et158/fit.py
sha256sum --quiet -c et158/locked.sha256
python et158/score.py
python et158/check.py
python et158/diagnosis.py
sha256sum --quiet -c et158/outputs.sha256
