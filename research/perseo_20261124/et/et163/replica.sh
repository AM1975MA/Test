#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet -c et163/inputs.sha256
unzip -qo private/ETF/Perseo_Q_Ricerca_20261213.zip -d inspect
python et163/run.py catalog
python et163/run.py all catalog
python et163/check.py
sha256sum --quiet -c et163/results.sha256
python et163/retro_run.py
python et163/audit.py
sha256sum --quiet -c et163/retro.sha256
