#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c et147s/inputs.sha256 et146/{inputs,locked}.sha256 et145/{inputs,locked}.sha256 et144/{inputs,locked}.sha256 et137/inputs.sha256 et142/outputs.sha256
python3 et146/axes.py
python3 et147s/fit147.py
sha256sum --quiet -c et147s/locked.sha256
python3 et147s/score147.py
python3 et147s/check147.py
sha256sum --quiet -c et147s/outputs.sha256
