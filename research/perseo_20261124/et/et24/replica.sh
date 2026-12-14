#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(realpath ../et21/codice)"
root=$(realpath "$1")
mkdir -p "$2" risultati
out=$(realpath "$2")
f=$(realpath INPUT.sha256)
(cd "$root"; sha256sum --quiet -c "$f")
g++ -std=c++17 -O3 -fopenmp -fPIC -shared ../et21/codice/cubo.cpp -o cubo.so
for step in ${STEPS:-dati stima valuta episodi correzioni verifica parti indice}; do
 echo ">>> $step"
 python3 -Bu "codice/$step.py" "$root" "$out"
done
