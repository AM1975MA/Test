#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c et143/inputs.sha256 et137/inputs.sha256 et139/outputs.sha256 et140/outputs.sha256 et141/outputs.sha256 et142/outputs.sha256
python3 et143/predict.py
sha256sum --quiet -c et143/locked.sha256
python3 et143/panel.py
python3 et143/evaluate.py
python3 et143/score.py
python3 et143/review.py
sha256sum --quiet -c et143/outputs.sha256
