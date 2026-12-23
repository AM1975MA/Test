#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c p3/input.sha256
python -B p3/predict.py
sha256sum --quiet -c p3/locked.sha256
sha256sum --quiet -c p3/eq17.sha256
python -B p3/score.py
python -B p3/checks.py
python -B p3/secondary.py
python -B p3/audit.py > privP3/riscontro.txt
grep -qx 'AUDIT_OK' privP3/riscontro.txt
sha256sum --quiet -c p3/results.sha256
echo REPLICA_OK
