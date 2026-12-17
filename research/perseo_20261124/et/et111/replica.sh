#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et111/inputs.sha256
sha256sum --quiet -c et108/locked.sha256
if [[ "${1:-}" = full ]];then
  work=$(mktemp -d)
  trap 'rm -rf -- "$work"' EXIT
  export ET79_Q="$work"
  python3 et79/core79.py
  python3 et111/predict.py
  sha256sum --quiet -c et111/locked.sha256
  python3 et111/book.py
  python3 et111/score.py
  python3 et111/check.py
fi
sha256sum --quiet -c et111/locked.sha256
sha256sum --quiet -c et111/outputs.sha256
echo 'ET111–113 OK'
