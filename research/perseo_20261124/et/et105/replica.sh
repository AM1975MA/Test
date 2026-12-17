#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et105/inputs.sha256
if [[ "${1:-}" = full ]];then
  work=$(mktemp -d)
  trap 'rm -rf -- "$work"' EXIT
  export ET79_Q="$work"
  python3 et79/core79.py
  python3 et105/pair.py
  sha256sum --quiet -c et105/locked.sha256
  python3 et105/book.py
  python3 et105/score.py
  python3 et105/check.py
fi
sha256sum --quiet -c et105/locked.sha256
sha256sum --quiet -c et105/outputs.sha256
echo 'ET105–107 OK'
