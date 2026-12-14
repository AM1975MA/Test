#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
sha256sum --quiet -c INPUT.sha256
sha256sum --quiet -c CONTROLLO.sha256
mkdir -p risultati
g++ -std=c++17 -O3 -fopenmp -fPIC -shared codice/cubo.cpp -o cubo.so
for step in prepara fase piani pannello
do
 echo ">>> $step"
 python3 -B "codice/$step.py"
done
