#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python base.py
python prevedi.py
python simula.py
python diagnosi.py
python controlli.py
python confine.py
python memoria.py
python verifica.py
