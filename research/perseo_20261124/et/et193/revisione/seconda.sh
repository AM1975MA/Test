#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et193/ORIGINE.txt
mkdir -p secondo193
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et192/lettura.cpp -o secondo193/lettura.so
for k in conti score bande verifica; do python -B et193/revisione/$k.py; done
python -B et193/verifica.py secondo193
