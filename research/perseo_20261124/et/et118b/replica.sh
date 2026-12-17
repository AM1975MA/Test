#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c et118/{locked,outputs}.sha256
python3 et118b/strategy.py
sha256sum --quiet -c et118b/locked.sha256
python3 et118b/measure.py
python3 et118b/check.py
sha256sum --quiet -c et118b/outputs.sha256
