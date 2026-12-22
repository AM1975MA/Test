#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B s4/lock.py
sha256sum --quiet -c s4/locked.sha256
python -B s4/audit.py
python -B s4/score.py
python -B s4/audit.py --score > priv4/riscontro.txt
cmp priv4/riscontro.txt s4/audit.txt
python -B s4/diagnosi.py
python -B s4/confirm.py
sha256sum --quiet -c s4/extra.sha256
python -B s4/confirm.py --score
sha256sum --quiet -c s4/results.sha256
echo REPLICA_OK
