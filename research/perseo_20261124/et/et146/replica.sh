#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c et146/inputs.sha256 et145/{outputs,locked,inputs}.sha256 et144/{inputs,locked}.sha256 et137/inputs.sha256 et139/outputs.sha256 et140/outputs.sha256 et141/outputs.sha256 et142/outputs.sha256
python3 et146/axes.py
python3 et146/models.py
sha256sum --quiet -c et146/locked.sha256
python3 et146/score146.py
sha256sum --quiet -c et146/outputs.sha256
python3 et146/check.py
