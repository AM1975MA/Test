#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
sha256sum --quiet -c W15/fonti.sha256
unzip -oq ../inputs/ETF/Perseo_W14.zip 'W14/*'
bash W14/replica.sh
bash W15/calcola.sh
bash W15/conti.sh
python W15/controllo_trail.py
python W15/verifica.py
python W15/extra.py
python W15/rapporto.py
sha256sum --quiet -c W15/esiti.sha256
