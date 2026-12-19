#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PERSEO_Q=private/ETF/Perseo_Q_Ricerca_20261213.zip ET79_Q="$PWD/inspect"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c direzione155/inputs.sha256
sha256sum --quiet -c direzione155/outputs.sha256
sha256sum --quiet -c et156/inputs.sha256
python et156/fit.py
python et156/cal.py
sha256sum --quiet -c et156/locked.sha256
python et156/score.py
python et156/diagnosis.py
python et156/check.py
sha256sum --quiet -c et156/outputs.sha256
