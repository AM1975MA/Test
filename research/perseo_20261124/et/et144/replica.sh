#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c et144/inputs.sha256 et137/inputs.sha256 et142/outputs.sha256
python3 et144/fit.py
sha256sum --quiet -c et144/locked.sha256
python3 et144/measure.py
python3 et144/bands.py
python3 et144/review.py
sha256sum --quiet -c et144/outputs.sha256
