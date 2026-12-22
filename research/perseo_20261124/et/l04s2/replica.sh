#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum --quiet -c s2/input.sha256
sha256sum --quiet -c prova/forecasts.sha256
sha256sum --quiet -c prova/locked.sha256
unzip -p inputs2/ETF/Perseo_ET179.zip private/ETF/Perseo_ET174.zip > inputs2/et174.zip
python -B s2/audit_input.py
python -B s2/lock.py
sha256sum --quiet -c s2/locked.sha256
python -B s2/audit_lock.py
python -B s2/score.py
python -B s2/audit_score.py
python -B s2/diagnosi.py
sha256sum --quiet -c s2/results.sha256
