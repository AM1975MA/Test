#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
sha256sum --quiet -c et205/FONTI.txt
for k in 195 195_input 196 197 198_ET199 200 201 202A 202B 203 204; do unzip -qn "../input/ETF/Perseo_ET$k.zip"; done
for k in et195/INPUT et196/INPUT et196/ALTRE_FONTI; do sha256sum --quiet -c "$k.txt"; done
mkdir -p tmp205 et205/out
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/trail.cpp -o tmp/trail.so
sha256sum --quiet -c et201/SHA256SUMS
sha256sum --quiet -c et202/SHA256SUMS
sha256sum --quiet -c et202b/SHA256SUMS
sha256sum --quiet -c et203/SHA256SUMS
sha256sum --quiet -c et204/SHA256SUMS
bash et205/calcola.sh
bash et205/verifica.sh
