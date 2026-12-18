#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PERSEO_Q=private/ETF/Perseo_Q_Ricerca_20261213.zip
export ET79_Q="$PWD/inspect"
unzip -qo "$PERSEO_Q" -d "$ET79_Q"
python et151/train.py
sha256sum --quiet -c et152/inputs.sha256
python et152/freeze.py
sha256sum --quiet -c et152/locked.sha256
python et152/accounts.py
python et152/analysis152.py
python et152/diagnostic.py
python et152/bridge.py
sha256sum --quiet -c et152/outputs.sha256
