#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p et132/{lock,out,b,c}
check_inputs(){
    sha256sum --quiet -c et132/inputs.sha256 et131/{inputs,locked,outputs}.sha256 et131/b/{locked,outputs}.sha256
}
check_inputs
python3 et132/base.py
sha256sum --quiet -c et132/locked.sha256
python3 et132/measure.py
sha256sum --quiet -c et132/outputs.sha256
python3 et132/review.py --score
python3 et132/opt.py lock
python3 et132/ties.py
sha256sum --quiet -c et132/b/locked.sha256
python3 et132/opt.py score
sha256sum --quiet -c et132/b/outputs.sha256
python3 et132/compare.py
sha256sum --quiet -c et132/c/outputs.sha256
python3 et132/review133.py --score --diagnostic
check_inputs
python3 et132/report.py
sha256sum --quiet -c et132/report.sha256
echo 'ET132, ET133, ET133B: OK'
