#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et114/inputs.sha256
if [[ "${1:-check}" == full ]]; then
    export ET79_Q=$(mktemp -d)
    trap 'rm -rf -- "$ET79_Q"' EXIT
    python3 et79/core79.py
    python3 et114/lock.py
    sha256sum --quiet -c et114/locked.sha256
    python3 et114/book.py
    python3 et114/score.py
    python3 et114/check.py
    python3 et114/horizon.py
fi
sha256sum --quiet -c et114/locked.sha256
sha256sum --quiet -c et114/outputs.sha256
echo 'ET114-117 OK'
