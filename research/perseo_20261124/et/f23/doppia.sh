#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p tmpver23x f23/doppia
if [ "${1-}" != "--unisci" ];then
 for m in TR USA EU; do
    python3 -B f23/doppia.py "$m"
    python3 -B f23/audit/verifica.py orig sim8 sim13r sim17r sim23x "tmpver23x/$m" "$m"
 done
fi
python3 -B f23/audit/unisci.py sim23x tmpver23x f23/doppia
sed "s/load('sim23','nav')/load('sim23x','nav')/" f23/revisione/stallo.py >tmpver23x/stallo.py
python3 -B tmpver23x/stallo.py
cp tmpver23x/stallo.csv f23/doppia/stallo.csv
python3 -B f23/contrasto.py
