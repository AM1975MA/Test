#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
unset PYTHONOPTIMIZE
sha256sum --quiet -c W24/privati.sha256
sha256sum --quiet -c W24/esiti.sha256
sed "s@W24/privato@W25/privato@g" W24/stop.py > W25/fit.py
python W25/fit.py
python W21/prefissi.py
python W24/origini.py
python W25/nomi.py
