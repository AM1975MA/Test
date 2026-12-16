#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et73/inputs.sha256
export ET64_ROOT=$(mktemp -d)
trap 'rm -rf -- "$ET64_ROOT"' EXIT
python - <<'PY'
from ad03.replica import prepare,Path,os
if not __debug__:raise RuntimeError('Assertions required')
prepare(Path('inputs/ETF'),Path(os.environ['ET64_ROOT']))
PY
for job in segments forecast books randoms measure leave readout review; do python -u "et73/$job.py"; done
python et73/observe.py --test
(cd et73 && sha256sum --quiet -c SHA256SUMS && echo 'All SHA-256 checks passed')
