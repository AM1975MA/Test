#!/usr/bin/env bash
# Da W08/stati. Predisporre prima gli input di fonti.sha256.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python prepara.py
python ricostruisci.py USA EU TR
python prepara_coda.py
for m in USA EU TR;do python coda.py "$m";done
python verifica.py
