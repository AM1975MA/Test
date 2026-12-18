#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p et135/{lock,out,b}
check_inputs(){
    sha256sum --quiet -c et135/inputs.sha256 et131/{inputs,locked,outputs,b/locked,b/outputs}.sha256 et132/{inputs,locked,outputs,b/locked,b/outputs,c/outputs}.sha256 et134/{inputs,locked,outputs,b/locked,b/outputs,report}.sha256
}
check_inputs
python3 et135/ranks.py
sha256sum --quiet -c et135/locked.sha256
python3 et135/measure.py
sha256sum --quiet -c et135/outputs.sha256
python3 et135/review.py --score
python3 et135/decompose.py
sha256sum --quiet -c et135/b/outputs.sha256
python3 et135/review_b.py
check_inputs
python3 et135/report.py
sha256sum --quiet -c et135/report.sha256
echo "ET135 + ET135B OK"
