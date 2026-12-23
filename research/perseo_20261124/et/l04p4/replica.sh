#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c p4/input.sha256
python -B p4/forecast4.py
sha256sum --quiet -c p4/locked.sha256
python -B p4/score4.py
sha256sum --quiet -c p4/eq17.sha256
python -B p4/checks4.py
python -B p4/riskbands.py
python -B p4/matched.py
python -B p4/audit4.py > privP4/riscontro.txt
grep -qx 'AUDIT_OK' privP4/riscontro.txt
sha256sum --quiet -c p4/results.sha256
echo REPLICA_OK
