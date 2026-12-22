#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
python et204/rischio.py
python et204/conto.py & pid=$!
python et204/trasferimento.py
wait "$pid"
for k in analisi diagnosi panieri;do python et204/$k.py;done
