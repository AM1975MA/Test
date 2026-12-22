#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
sha256sum --quiet -c et202b/FONTI.txt
for k in 195 195_input 196 197 198_ET199 200 201 202A; do unzip -qn "../input/ETF/Perseo_ET$k.zip"; done
for k in et195/INPUT et196/INPUT et196/ALTRE_FONTI; do sha256sum --quiet -c "$k.txt"; done
mkdir -p tmp202b et202b/out
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/trail.cpp -o tmp/trail.so
sha256sum --quiet -c et201/SHA256SUMS
sha256sum --quiet -c et202/SHA256SUMS
python et202b/lista.py
set -e;for k in coppie pesi piani prezzi;do python et202b/$k.py;done
python et202b/conto.py & pid=$!
python et202b/trasferimento.py
wait "$pid"
python et202b/analisi.py
echo 'Motori e analisi ET202B verificati'
