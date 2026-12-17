#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash et96/replica.sh
sha256sum --quiet -c et102/inputs.sha256
sha256sum --quiet -c et102/engines.sha256
if [ "${1:-check}" = "full" ]; then
    export ET79_Q=$(mktemp -d)
    trap 'rm -rf -- "$ET79_Q"' EXIT
    python3 et79/core79.py
    python3 et102/freeze.py
    sha256sum --quiet -c et102/locked.sha256
    python3 et102/score.py
    python3 et102/book.py
    python3 et102/risk_test.py
    python3 et102/audit.py
elif [ "${1:-check}" != "check" ]; then exit 2; fi
sha256sum --quiet -c et102/locked.sha256
sha256sum --quiet -c et102/outputs.sha256
echo 'ET102-104: OK'
