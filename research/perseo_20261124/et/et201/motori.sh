#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
sha256sum --quiet -c et201/FONTI.txt
for k in 195 195_input 196 197 198_ET199 200; do unzip -qn "../input/ETF/Perseo_ET$k.zip"; done
for k in et195/INPUT et196/INPUT et196/ALTRE_FONTI; do sha256sum --quiet -c "$k.txt"; done
mkdir -p tmp201 et201/out
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/trail.cpp -o tmp/trail.so
for s in riduzione coppie pesi201 piani prezzi; do
 echo "$s"
 python "et201/$s.py"
done
python et201/conto.py & pid=$!
python et201/trasferimento.py
wait "$pid"
echo 'Motori ET201 completati'
