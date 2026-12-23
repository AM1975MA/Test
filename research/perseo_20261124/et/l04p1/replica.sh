#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c p1/input.sha256
sha256sum --quiet -c p1/prepared.sha256
python -B p1/forecast.py
sha256sum --quiet -c p1/locked.sha256
python -B p1/score.py
python -B p1/checks.py
python -B p1/extra.py
python -B p1/audit.py > privP/riscontro.txt
cmp privP/riscontro.txt p1/audit.txt
sha256sum --quiet -c p1/results.sha256
echo REPLICA_OK
