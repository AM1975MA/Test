#!/usr/bin/env bash
# From research/perseo_20261124/et
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et84/inputs.sha256
if [ "${1:-check}" = "full" ]; then
    export ET79_Q=$(mktemp -d)
    trap 'rm -rf -- "$ET79_Q"' EXIT
    python3 et79/core79.py
    python3 et84/study.py
    sha256sum --quiet -c et84/locked.sha256
    python3 et84/accounts.py
    python3 et84/measure.py
    python3 et84/audit.py
elif [ "${1:-check}" != "check" ]; then exit 2; fi
sha256sum --quiet -c et84/locked.sha256
sha256sum --quiet -c et84/outputs.sha256
echo 'ET84-86, ET86B: OK'
