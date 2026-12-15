#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=7 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(realpath ../et21/codice)"
root=$(realpath "$1")
p24=$(realpath "$2")
p25=$(realpath "$3")
mkdir -p "$4" risultati
out=$(realpath "$4")
f=$(realpath ../et24/INPUT.sha256)
(cd "$root"; sha256sum --quiet -c "$f")
f=$(realpath ../et24/PRIVATI.sha256)
(cd "$p24"; sha256sum --quiet -c "$f")
f=$(realpath ../et25/PRIVATI.sha256)
(cd "$p25"; grep -E 'geo.npy|_(1|5|10|21).npz' "$f" | sha256sum --quiet -c -)
g++ -std=c++17 -O3 -fopenmp -fPIC -shared codice/surrogati.cpp -o "$out/sim.so"
for step in nullo previsioni valuta diagnosi; do
    python3 -Bu "codice/$step.py" "$root" "$p24" "$p25" "$out"
done
test ! -f CALCOLI.sha256 || sha256sum --quiet -c CALCOLI.sha256
test ! -f PRIVATI.sha256 || (cd "$out"; sha256sum --quiet -c "$OLDPWD/PRIVATI.sha256")
