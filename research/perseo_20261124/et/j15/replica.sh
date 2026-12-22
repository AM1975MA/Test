#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum -c J15/input.sha256
mkdir -p private privB
unzip -qo ../Perseo_L04S3.zip 'priv2/*' 'priv3/*' 's3/log*'
unzip -qo ../Perseo_EQ10.zip eq10/motore.cpp eq10/conti.csv tmp10/segnali.npz
unzip -qo input/ETF/Perseo_ET201.zip 'tmp201/piani_*.npz' tmp201/olc.npz
unzip -qo input/ETF/Perseo_ET195_input.zip 'et182/broker*' 'tmp/prices*'
python J15/previsioni.py
python J15/motoreB.py
for a in TR EU USA; do
 python J15/conti.py "$a"
 python J15/contiB.py "$a"
done
for f in sintesi bande analisiB bandeB verifica rapporto; do python "J15/$f.py"; done
sha256sum -c J15/risultati.sha256
