#!/usr/bin/env bash
# Run from research/perseo_20261124/et. Default verifies the saved experiment offline.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
case "${1:-check}" in
  full)
    sha256sum --quiet -c et76/inputs.sha256
    export ET64_ROOT=$(mktemp -d)
    trap 'rm -rf -- "$ET64_ROOT"' EXIT
    python3 - <<'PY'
from ad03.replica import prepare
from pathlib import Path
import os
prepare(Path('inputs/ETF').resolve(),Path(os.environ['ET64_ROOT']))
PY
    python3 et76/ledger.py
    python3 et76/measure.py
    python3 et76/attribution.py
    python3 et76/randomized.py
    python3 et78c/omissions.py
    ;;
  check) ;;
  *) echo 'Use check or full' >&2; exit 2 ;;
esac
python3 et78c/diagnosis.py
python3 et78c/audit.py
sha256sum --quiet -c et78c/results.sha256
echo 'ET78C OK'
