#!/usr/bin/env bash
# Eseguire dalla radice dell'archivio privato su Linux.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p tmp02 tmp193 eq02/out
sha256sum --quiet -c eq02/input.sha256 stock/dipendenze.sha256 stock/risultati.sha256
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/trail.cpp -o tmp/trail.so
python -B eq02/ranking02.py B
python -B eq02/ranking02.py C
python -B eq02/ranking02.py test
python -B eq02/rischio.py B C
python -B eq02/freno.py
python -B eq02/verifica_freno.py
for t in A B C; do
 if test "$t" != A; then python -B eq02/din.py "$t"; fi
 python -B eq02/motori.py "$t"
 python -B eq02/simula.py "$t"
done
python -B eq02/analisi.py
python -B eq02/controlli.py
python -B eq02/componenti.py
python -B eq02/rapporto.py
