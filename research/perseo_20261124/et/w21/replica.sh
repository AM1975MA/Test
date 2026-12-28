#!/bin/bash
# Dalla radice di replica con W21 e i 14 zip indicati in input.sha256.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
if [[ -d W21/privato || -d W19 || -d D2 ]]; then echo "Usare una radice nuova con solo W21 senza privato"; exit 1;fi
bash W21/prepara.sh "$1"
python W21/prefissi.py >W21/prefissi.txt
python W21/esegui.py
for p in statistica verifica rientri;do python "W21/$p.py" > "W21/$p.txt";done
sha256sum --quiet -c W21/esiti.sha256
sha256sum --quiet -c W21/privati.sha256
