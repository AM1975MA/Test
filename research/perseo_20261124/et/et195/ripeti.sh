#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
sha256sum --quiet -c et195/INPUT.txt
python tmp195/classifica.py
sha256sum -c et195/MAPPE.txt
g++ -std=c++17 -O3 -ffp-contract=off -fPIC -shared et182/trail.cpp -o tmp/trail.so
for s in base195 scambi selezione pesi; do python et195/$s.py; done
# Conti in sequenza per ridurre la memoria durante la compressione.
for m in USA EU TR; do python -c "import sys;sys.path.insert(0,'et195');import conti;conti.execute('$m')"; done
(cd tmp195 && sha256sum --quiet -c ../et195/RISULTATI.txt)
for s in analisi bande ingressi rapporto; do python et195/$s.py; done
for s in verifica_esclusioni verifica_coppie verifica_conti; do python et195/revisione/$s.py; done
(cd et195 && sha256sum --quiet -c SHA256SUMS)
sha256sum --quiet -c et195/PRIVATI.txt
echo 'Replica ET195 verificata'
