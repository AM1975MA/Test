#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PERSEO_Q=private/ETF/Perseo_Q_Ricerca_20261213.zip
export ET79_Q="$PWD/inspect"
sha256sum --quiet -c et152/inputs.sha256
python et153/core.py
python et153/learn153.py
sha256sum --quiet -c et153/locked.sha256
python et153/run153.py
python et153/evaluate.py
python et153/check.py
python et153/exposure.py
sha256sum --quiet -c et153/outputs.sha256
