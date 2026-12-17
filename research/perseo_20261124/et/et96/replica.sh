#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et96/inputs.sha256
sha256sum --quiet -c et87/inputs.sha256
if [ "${1:-check}" = "full" ]; then
    export ET79_Q=$(mktemp -d)
    trap 'rm -rf -- "$ET79_Q"' EXIT
    python3 et79/core79.py
    python3 et96/engine96.py
    python3 et96/predict96.py
    sha256sum --quiet -c et96/locked.sha256
    python3 et96/score96.py
    python3 et96/book96.py
    python3 et96/audit96.py
    python3 et96/detail96.py
elif [ "${1:-check}" != "check" ]; then exit 2; fi
sha256sum --quiet -c et96/locked.sha256
sha256sum --quiet -c et96/outputs.sha256
echo 'ET96-98: OK'
