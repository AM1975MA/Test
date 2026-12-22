#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
sha256sum --quiet -c et197/FONTI.txt
for k in 195 195_input 196; do unzip -qn "../input/ETF/Perseo_ET$k.zip"; done
for k in et195/INPUT et196/INPUT et196/ALTRE_FONTI; do sha256sum --quiet -c "$k.txt"; done
mkdir -p tmp197 et197/out
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/trail.cpp -o tmp/trail.so
for s in prepara universi segnali verifica_segnali scambi selezione pesi197 piani prezzi conto chiusa analisi motivi revisore; do
 echo "$s"
 python "et197/$s.py"
done
sha256sum --quiet -c et197/RISULTATI.txt
echo "ET197 verificato"
