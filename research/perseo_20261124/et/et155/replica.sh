#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PERSEO_Q=private/ETF/Perseo_Q_Ricerca_20261213.zip
export ET79_Q="$PWD/inspect"
sha256sum --quiet -c et152/inputs.sha256
sha256sum --quiet -c et153/locked.sha256
sha256sum --quiet -c et154/locked.sha256
sha256sum --quiet -c et155/deps.sha256
for step in fit decide audit; do python et155/$step.py; done
sha256sum --quiet -c et155/locked.sha256
for step in run metrics check extra europe; do python et155/$step.py; done
sha256sum --quiet -c et155/outputs.sha256
python et155/report.py
