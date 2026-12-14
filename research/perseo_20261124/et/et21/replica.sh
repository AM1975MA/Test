#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONWARNINGS="ignore:invalid value encountered in divide:RuntimeWarning"
for file in INPUT.sha256 INPUT_D.sha256 BLOCCO.txt BLOCCO2.txt BLOCCO5.txt; do sha256sum --quiet -c "$file"; done
g++ -std=c++17 -O3 -fopenmp -fPIC -shared codice/cubo.cpp -o cubo.so
for step in movimento stima valida casualita diagnosi scala esteso pannello21 verifica; do
 echo ">>> $step"
 python3 -B "codice/$step.py"
done
if test -f codice/rapporto.py; then python3 -B codice/rapporto.py; fi
python3 -B codice/stampa.py
