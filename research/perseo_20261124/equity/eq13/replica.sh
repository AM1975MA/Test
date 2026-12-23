#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# Dalla radice del pacchetto EQ12 riunito a eq13 e al file et182/prices.py.
sha256sum --quiet -c CONTENUTI.sha256
echo 'a71d43dff8192a6b0f6ff9b96e6ba79b26c4a9d849ba6e5207ad843d6f774fc4  et182/prices.py' | sha256sum --check -
mkdir tmp12
mkdir tmp12/{A,C}
g++ -O3 -ffp-contract=off -fPIC -shared -std=c++17 et182/trail.cpp -o tmp12/trail.so
python eq13/prepara.py
python eq13/segnali.py
python eq13/conti.py A
python eq13/conti.py C
python eq13/anomalie.py
python eq13/verifica.py
python eq13/misure.py
python eq13/controlli.py
python eq13/periodi.py
python eq13/rapporto.py
