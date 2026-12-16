#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et83/inputs.sha256
sha256sum --quiet -c et79/outputs.sha256
if [ "${1:-check}" = "full" ]; then
  export ET79_Q=$(mktemp -d)
  trap 'rm -rf -- "$ET79_Q"' EXIT
  python3 et79/core79.py
  python3 et83/decision.py
  python3 et83/score83.py
  python3 et83/account83.py
  python3 et83/observed.py forecast
  python3 et83/observed.py measure
elif [ "${1:-check}" != "check" ]; then exit 2; fi
python3 et83/check83.py
sha256sum --quiet -c et83/outputs.sha256
