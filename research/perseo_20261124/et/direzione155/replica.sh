#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PERSEO_Q=private/ETF/Perseo_Q_Ricerca_20261213.zip ET79_Q="$PWD/inspect"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c et155/locked.sha256
sha256sum --quiet -c et154/locked.sha256
sha256sum --quiet -c direzione155/inputs.sha256
python direzione155/audit.py
python direzione155/invariance.py >direzione155/invariance.txt
python direzione155/extra.py
python direzione155/ticker.py >direzione155/ticker.log
sha256sum --quiet -c direzione155/outputs.sha256
