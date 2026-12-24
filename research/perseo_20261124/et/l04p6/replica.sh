#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c p6/input.sha256
python -B p6/forecast.py
sha256sum --quiet -c p6/locked.sha256
sha256sum --quiet -c p6/test.sha256
python -B p6/lead.py
python -B p6/score.py
python -B p6/checks.py
python -B p6/extra.py
python -B p6/direct.py
sha256sum --quiet -c p6/direct.sha256
python -B p6/direct_score.py
python -B p6/direct_checks.py
python -B p6/audit.py >priv6/check.txt
grep -qx 'AUDIT_OK' priv6/check.txt
sha256sum --quiet -c p6/results.sha256
echo REPLICA_OK
