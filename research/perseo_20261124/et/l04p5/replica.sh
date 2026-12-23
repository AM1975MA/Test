#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c p5/input.sha256
python -B p5/forecast5.py
sha256sum --quiet -c p5/locked.sha256
python -B p5/regimes.py
python -B p5/score5.py
sha256sum --quiet -c p5/eq17.sha256
python -B p5/checks5.py
python -B p5/extra5.py
mkdir -p wide
python -B p5/wide5.py
sha256sum --quiet -c p5/wide.sha256
cp wide/predictions.csv p5/wide_predictions.csv
python -B p5/wide_out.py
python -B p5/wide_score.py
python -B p5/audit5.py > privP5/riscontro.txt
grep -qx 'AUDIT_OK' privP5/riscontro.txt
sha256sum --quiet -c p5/results.sha256
echo REPLICA_OK
