#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c et149/inputs.sha256
python3 et149/panel.py
python3 et149/online.py
sha256sum --quiet -c et149/locked.sha256
python3 et149/check.py
python3 et149/measure.py
python3 et149/diagnostic.py
python3 et149/query.py USA 2026-10-02 > et149/example.csv
sha256sum --quiet -c et149/outputs.sha256
