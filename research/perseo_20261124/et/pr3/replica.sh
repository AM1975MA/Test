#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash pr3/prepara.sh "$1"
python3 pr3/motore.py
python3 pr3/prova.py FULL
python3 pr3/prova.py PARTI
python3 pr3/verifiche.py
python3 pr3/episodi.py
if [ -f pr3/risultati.sha256 ];then sha256sum --quiet -c pr3/risultati.sha256;fi
