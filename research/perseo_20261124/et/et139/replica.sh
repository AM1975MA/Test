#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum --quiet -c et139/inputs.sha256 et137/inputs.sha256 et138/outputs.sha256
for step in predict score review; do python3 et139/$step.py; done
sha256sum --quiet -c et139/outputs.sha256
