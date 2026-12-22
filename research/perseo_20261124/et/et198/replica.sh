#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
sha256sum --quiet -c et198/FONTI.txt
for k in 195 195_input 196 197; do unzip -qn "../input/ETF/Perseo_ET$k.zip"; done
for k in et195/INPUT et196/INPUT et196/ALTRE_FONTI; do sha256sum --quiet -c "$k.txt"; done
mkdir -p tmp198 et198/out
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/trail.cpp -o tmp/trail.so
python et198/prezzi.py
python et198/conto.py
python et198/diagnosi.py
python et198/adattivo.py
python et198/selezione199.py
python et198/prezzi.py --199
python et198/conto.py --199
python et198/analisi.py
python et198/diagnosi199.py
python et198/revisore.py
sha256sum --quiet -c et198/RISULTATI.txt
echo 'Replica ET198 ed ET199 verificata'
