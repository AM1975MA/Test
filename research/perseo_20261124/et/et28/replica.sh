#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python core.py
python testk.py
python apprendi.py
python rischio.py
python liberi.py
python robust.py
python trasferimento.py
g++ -O3 -march=native -fopenmp -std=c++17 potenza.cpp -o potenza
OMP_NUM_THREADS=6 ./potenza > out/potenza.csv
python sensibile.py
python valida.py
