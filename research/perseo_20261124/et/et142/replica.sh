#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c et142/inputs.sha256 et137/inputs.sha256 et139/outputs.sha256 et140/outputs.sha256 et141/outputs.sha256
for step in freeze score review; do python3 et142/$step.py; done
sha256sum --quiet -c et142/outputs.sha256
