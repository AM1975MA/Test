#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum --quiet -c et138/aux.sha256 et137/inputs.sha256
for step in freeze score review; do python3 et138/$step.py; done
sha256sum --quiet -c et138/outputs.sha256
