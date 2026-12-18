#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p et136/{lock,out,b}
check_inputs(){
    sha256sum --quiet -c et136/inputs.sha256 et131/{inputs,locked,outputs,b/locked,b/outputs}.sha256 et132/{inputs,locked,outputs,b/locked,b/outputs,c/outputs}.sha256 et134/{inputs,locked,outputs,b/locked,b/outputs,report}.sha256 et135/{inputs,locked,outputs,b/outputs,report}.sha256
}
check_inputs
python3 et136/predict.py
sha256sum --quiet -c et136/locked.sha256
python3 et136/score.py
sha256sum --quiet -c et136/outputs.sha256
python3 et136/review.py --score
python3 et136/tails.py
sha256sum --quiet -c et136/b/outputs.sha256
python3 et136/review_b.py
check_inputs
python3 et136/report.py
sha256sum --quiet -c et136/report.sha256
echo "ET136 + ET136B OK"
