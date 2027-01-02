#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="$(cd "${1:?Indicare la directory degli archivi Perseo}" && pwd)"
sha256sum --quiet -c pr5/riferimenti.sha256
mkdir -p pr5/out priv5/tc 
bash pr3/prepara.sh "$A"
python3 pr5/base5.py
python3 pr5/prova5.py FULL
python3 pr5/libero.py FULL
python3 pr5/libero.py PARTI
python3 pr5/controlli.py
python3 pr5/episodi5.py
sha256sum --quiet -c pr5/risultati.sha256
