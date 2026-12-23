#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B s5/audit.py
python -B s5/lock.py
sha256sum --quiet -c s5/locked.sha256
python -B s5/score.py
python -B s5/audit.py --score > priv5/riscontro.txt
cmp priv5/riscontro.txt s5/audit.txt
python -B s5/matched.py
python -B s5/html.py
sha256sum --quiet -c s5/results.sha256
echo REPLICA_OK
