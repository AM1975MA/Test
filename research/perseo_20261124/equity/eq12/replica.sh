#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
# Eseguire in una cartella di replica con dipendenze verificate, senza tmp12 preesistente.
mkdir tmp12
mkdir -p eq12/{A,C}
sha256sum --quiet -c eq12/input.sha256
g++ -O3 -ffp-contract=off -fPIC -shared -std=c++17 et182/trail.cpp -o tmp12/trail.so
for step in origine contesto fattori mercati; do python eq12/$step.py; done
python eq12/portafogli.py ciclo
for tag in A C; do
 for step in scelta etichette stime portafogli quadratura; do python eq12/$step.py "$tag"; done
done
python eq12/prefisso19.py
for stage in monte valle; do python eq12/prefissi.py "$stage"; done
for step in stress lettura rapporto; do python eq12/$step.py; done
