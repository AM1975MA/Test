#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum --quiet -c et140/inputs.sha256 et137/inputs.sha256 et139/outputs.sha256
python3 et140/predict.py
OPENBLAS_NUM_THREADS=1 python3 et140/score.py
python3 et140/extra.py
OPENBLAS_NUM_THREADS=1 python3 et140/review.py
sha256sum --quiet -c et140/outputs.sha256
