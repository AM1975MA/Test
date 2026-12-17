#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et127/inputs.sha256
python3 et127/freeze.py
sha256sum --quiet -c et127/locked.sha256
python3 et127/sim.py
sha256sum --quiet -c et127/post.sha256
python3 et127/measure127.py
sha256sum --quiet -c et127/outputs.sha256
