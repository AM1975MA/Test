#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et64/inputs.sha256
export ET64_ROOT=$(mktemp -d)
trap 'rm -rf -- "$ET64_ROOT"' EXIT
python - <<'PY'
from ad03.replica import prepare,Path,os
if not __debug__: raise RuntimeError('Assertions required')
prepare(Path('inputs/ETF'),Path(os.environ['ET64_ROOT']))
PY
for job in panel estimate accounts evaluate verify; do python -u "et64/$job.py"; done
if [[ -f et64/SHA256SUMS ]]; then (cd et64 && sha256sum --quiet -c SHA256SUMS); fi
