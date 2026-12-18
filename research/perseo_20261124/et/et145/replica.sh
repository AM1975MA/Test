#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c et145/inputs.sha256 et144/{inputs,locked}.sha256 et137/inputs.sha256 et139/outputs.sha256 et140/outputs.sha256 et141/outputs.sha256 et142/outputs.sha256
python3 et145/geometry.py
python3 et145/train.py
sha256sum --quiet -c et145/locked.sha256
python3 et145/score.py
python3 et145/review.py
sha256sum --quiet -c et145/outputs.sha256
