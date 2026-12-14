#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
sha256sum -c INPUT.sha256
g++ -std=c++17 -O3 -fopenmp -fPIC -shared codice/cubo.cpp -o cubo.so
for step in geometria basi ortogonale walsh risultati esatta diagnosi risposta ultima verifica riferimento
do
  echo ">>> $step"
  python3 -B "codice/$step.py"
done
if [ "${PDF:-1}" = 1 ]; then python3 -B codice/rapporto.py; fi
