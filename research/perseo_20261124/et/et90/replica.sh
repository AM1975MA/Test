#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et90/inputs.sha256
if [[ "${1:-}" = full ]]; then
    work=$(mktemp -d)
    trap 'rm -rf -- "$work"' EXIT
    export ET79_Q="$work"
    python3 et79/core79.py
    python3 et90/predict.py
    sha256sum --quiet -c et90/locked.sha256
    python3 et90/measure.py
    python3 et90/account90.py
    python3 et90/check.py
fi
sha256sum --quiet -c et90/locked.sha256
sha256sum --quiet -c et90/outputs.sha256
echo 'ET90–92 · Impronte verificate'
