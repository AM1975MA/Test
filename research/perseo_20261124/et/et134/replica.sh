#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p et134/{lock,out,b}
check_inputs(){
    sha256sum --quiet -c et134/inputs.sha256 et131/{inputs,locked,outputs,b/locked,b/outputs}.sha256 et132/{inputs,locked,outputs,b/locked,b/outputs,c/outputs}.sha256
}
check_inputs
python3 et134/lock.py
sha256sum --quiet -c et134/locked.sha256
python3 et134/measure134.py
sha256sum --quiet -c et134/outputs.sha256
python3 et134/review.py --score
python3 et134/bridge.py
sha256sum --quiet -c et134/b/locked.sha256
python3 et134/diagnose.py
sha256sum --quiet -c et134/b/outputs.sha256
check_inputs
python3 et134/review_b.py
python3 et134/report.py
sha256sum --quiet -c et134/report.sha256
echo "ET134 + ET134B OK"
