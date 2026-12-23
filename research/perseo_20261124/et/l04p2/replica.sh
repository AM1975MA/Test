#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c p2/input.sha256
python -B p2/network.py
python -B p2/forecast.py
sha256sum --quiet -c p2/locked.sha256
python -B p2/score.py
python -B p2/patterns.py
python -B p2/isolate.py
sha256sum --quiet -c p2/solo.sha256
python -B p2/extra.py
python -B p2/audit.py > privP2/riscontro.txt
cmp privP2/riscontro.txt p2/audit.txt
sha256sum --quiet -c p2/results.sha256
echo REPLICA_OK
