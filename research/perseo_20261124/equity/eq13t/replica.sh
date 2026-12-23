#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# Dalla radice del pacchetto EQ12 estratto in un percorso nuovo insieme a eq13t, eq13 e prices.py.
sha256sum --quiet -c CONTENUTI.sha256
sha256sum --quiet -c eq13t/dipendenze.sha256
mkdir tmp12
mkdir tmp12/{A,C}
for tag in A C;do cp esecuzione/$tag/date_*.csv tmp12/$tag/;done
g++ -O3 -ffp-contract=off -fPIC -shared -std=c++17 et182/trail.cpp -o tmp12/trail.so
python eq13/prepara.py
python eq13t/segnali.py
python eq13t/conti.py
python eq13t/prudente.py
python eq13t/controllo.py
python eq13t/rapporto.py
