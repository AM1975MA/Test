#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c p18/source.sha256
unzip -oq src/ETF/Perseo_L04P6.zip
python -B p18/model.py
sha256sum --quiet -c p18/locked.sha256
python -B p18/evaluate.py
python -B p18/check.py
sha256sum --quiet -c p18/results.sha256
echo REPLICA_OK
