#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
python et205/piani.py
python et205/conto.py & pid=$!
python et205/trasferimento.py
wait "$pid"
for k in analisi diagnosi panieri;do python et205/$k.py;done
