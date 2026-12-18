#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c et148/inputs.sha256
python3 et148/tag.py
sha256sum --quiet -c et148/data.sha256
python3 et148/learn.py
sha256sum --quiet -c et148/locked.sha256
python3 et148/audit.py
python3 et148/measure.py
python3 et148/extra.py
python3 et148/finalize.py
python3 et148/forward.py
python3 et148/ledger.py
python3 et148/query.py USA 2026-10-02 5 > et148/example.csv
sha256sum --quiet -c et148/outputs.sha256
