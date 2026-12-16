#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ "${1:-check}" = "full" ]; then
  export ET79_Q=$(mktemp -d)
  trap 'rm -rf -- "$ET79_Q"' EXIT
  python3 et79/core79.py
  python3 et79/train.py
  python3 et79/test_clock.py
  python3 et79/score.py
  python3 et79/account.py
  python3 et79/evidence.py
  python3 et79/scale.py predict
  python3 et79/scale.py score
  python3 et79/follow.py predict
  python3 et79/follow.py test
elif [ "${1:-check}" != "check" ]; then exit 2; fi
python3 et79/check.py
sha256sum --quiet -c et79/outputs.sha256
