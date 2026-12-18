#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et129/inputs.sha256
python3 et129/lock129.py
sha256sum --quiet -c et129/locked.sha256
sha256sum --quiet -c et129/check_inputs.sha256
python3 et129/run129.py
python3 et129/evaluate.py
sha256sum --quiet -c et129/outputs.sha256
python3 et129/diagnose.py
sha256sum --quiet -c et129/extra.sha256
python3 et129/report.py
