#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p workf7/tmp12 workf7/eq12/{A,C}
for path in inputs et182 m5 m6.py; do ln -sfn ../"$path" workf7/"$path"; done
cp eq12/{fattori,scelta}.py workf7/eq12/
unzip -op inputs208/ETF/Perseo_EQ14.zip tmp12/u19.csv.gz >workf7/tmp12/u19.csv.gz
for m in TR USA EU;do ln -sfn ../../tmp12/prices_$m.npz workf7/tmp12/;done
cd workf7
rm -f tmp12/A/fit tmp12/C/fit
python eq12/fattori.py
for t in A C;do python eq12/scelta.py "$t";done
python ../et208/f7/verifica.py
python ../et208/f7/prefisso.py

cd ..
python et208/f7/controllo.py
