#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(realpath ../et24/codice):$(realpath ../et21/codice)"
root=$(realpath "$1")
p24=$(realpath "$2")
mkdir -p "$3" risultati
out=$(realpath "$3")
test "$out" != "$p24"
f=$(realpath INPUT.sha256)
g=$(realpath ../et24/PRIVATI.sha256)
(cd "$root"; sha256sum --quiet -c "$f")
(cd "$p24"; sha256sum --quiet -c "$g")
for step in ${STEPS:-geometria modelli punteggi diagnosi estensione controlli indice}; do
 echo ">>> $step"
 python3 -Bu "codice/$step.py" "$root" "$p24" "$out"
done
