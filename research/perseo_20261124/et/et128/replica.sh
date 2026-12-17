#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et128/inputs.sha256
python3 et128/lock128.py
sha256sum --quiet -c et128/locked.sha256
sha256sum --quiet -c et128/check_inputs.sha256
python3 et128/run128.py
python3 et128/evaluate.py
sha256sum --quiet -c et128/outputs.sha256
python3 et128/diagnose.py
sha256sum --quiet -c et128/extra.sha256
