#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PERSEO_Q=private/ETF/Perseo_Q_Ricerca_20261213.zip
export ET79_Q="$PWD/inspect"
sha256sum --quiet -c et152/inputs.sha256
sha256sum --quiet -c et153/locked.sha256
python et154/common154.py
python et154/panel154.py
python et154/decide154.py
sha256sum --quiet -c et154/locked.sha256
python et154/run154.py
python et154/metrics.py
python et154/check154.py
sha256sum --quiet -c et154/outputs.sha256
python et154/report.py
