#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c W12/fonti.sha256
python W12/prova.py
python W12/statistiche.py
python W12/diagnosi.py
python W12/revisione.py
sha256sum --quiet -c W12/esiti.sha256
python W12/rapporto.py
