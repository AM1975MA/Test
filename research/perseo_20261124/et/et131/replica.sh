#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p et131/{b,out,lock}
sha256sum --quiet -c et130/{first,second,outputs}.sha256
sha256sum --quiet -c et131/inputs.sha256
python3 et131/freeze.py
sha256sum --quiet -c et131/locked.sha256
python3 et131/review.py --refs
python3 et131/score.py
python3 et131/stats.py
sha256sum --quiet -c et131/outputs.sha256
python3 et131/review.py --score
python3 et131/level.py lock
sha256sum --quiet -c et131/b/locked.sha256
python3 et131/level.py score
sha256sum --quiet -c et131/b/outputs.sha256
sha256sum --quiet -c et130/{first,second,outputs}.sha256
python3 et131/review_b.py
python3 et131/report.py
sha256sum --quiet -c et131/report.sha256
echo "ET131 and ET131B verified"
