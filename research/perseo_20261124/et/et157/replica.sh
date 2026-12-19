#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PERSEO_Q=private/ETF/Perseo_Q_Ricerca_20261213.zip ET79_Q="$PWD/inspect"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c et157/inputs.sha256
python et157/fit.py
sha256sum --quiet -c et157/locked.sha256
python et157/score.py
python et157/check.py
sha256sum --quiet -c et157/outputs.sha256
