#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
sha256sum --quiet -c et126/costi/inputs.sha256
python3 -B et126/costi/measure.py
sha256sum --quiet -c et126/costi/outputs.sha256
