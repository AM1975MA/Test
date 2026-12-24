#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c et206/input.sha256
unzip -qo raw/ETF/Perseo_EQ12.zip
unzip -qo raw/ETF/Perseo_EQ13T.zip
unzip -qo raw/ETF/Perseo_EQ16.zip 'work/tmp16/proposte*'
unzip -qo input/ETF/Perseo_EQ17_dati.zip 'conto_TR/*' 'controlli/conti_rettificata.csv' 'controlli/conti_volume.csv'
sha256sum --quiet -c eq13t/dipendenze.sha256
mkdir -p out priv
for t in A C;do cp esecuzione/$t/date_*.csv tmp12/$t/;done
g++ -O3 -ffp-contract=off -fPIC -shared -std=c++17 et182/trail.cpp -o tmp12/trail.so
g++ -O3 -ffp-contract=off -fPIC -shared -std=c++17 eq11/motore.cpp -o tmp12/motore.so
python eq13/prepara.py
for task in simula progressivo analisi episodi;do python et206/$task.py;done
