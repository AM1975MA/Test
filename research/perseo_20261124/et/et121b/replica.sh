#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c et118/{locked,outputs}.sha256 et119/{locked,outputs}.sha256
python3 et121b/freeze.py
sha256sum --quiet -c et121b/locked.sha256
python3 et121b/score.py
python3 et121b/check.py
sha256sum --quiet -c et121b/outputs.sha256
