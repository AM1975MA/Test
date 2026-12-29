#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD/f18"
U=f18/comparabili
mkdir -p sim18c "$U"/{audit,revisione,risultati}
for m in TR USA EU; do
    python3 -B "$U/conto.py" orig sim3 sim8 sim13r sim18c "$m"
done
python3 -B "$U/revisione/verifica.py" orig sim8 sim13r sim18c "$U/revisione"
python3 -B "$U/audit/verifica.py" orig sim8 sim13r sim17r sim18c "$U/audit" TR USA EU
python3 -B "$U/analisi.py"
