#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
sha256sum --quiet -c et196/INPUT.txt
sha256sum --quiet -c et196/ALTRE_FONTI.txt
mkdir -p tmp193 tmp196 et196/out
python et196/esegui.py
python et196/esegui.py --prezzi
for s in analisi bande paniere; do python et196/$s.py; done
python et196/revisione/audit.py --out tmp196
mv tmp196/{copertura_piani,copertura_eseguiti,valuta_piani}.csv et196/out/
python et196/revisione/revisore.py
python et196/revisione/replica.py tutti
sha256sum --quiet -c et196/RISULTATI.txt
echo 'Replica ET196 verificata'
