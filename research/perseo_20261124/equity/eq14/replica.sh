#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# Radice della replica EQ13T già eseguita, in una copia di lavoro privata. Vedere README.
sha256sum --quiet -c eq14/fonti.sha256
unzip -qn archive/PERSEO_U19_DATI_COMPLETI.zip 'data/*' -d u19
unzip -qn archive/ETF/Perseo_F29_Ricerca.zip -d orig
unzip -qn archive/ETF/Perseo_F7_PROMOSSO*zip 'project/u87_esecuzione/NASTRO*' 'project/u90/risultati/ORDINI*' 'project/u91/risultati/piani_rotazioni.csv' 'project/u94/results/decisioni.csv.gz' -d orig/Perseo_F29/frozen
sha256sum --quiet -c eq12/input.sha256
PYTHONPATH=eq12 python -c "from mercati import barre;barre()"
python eq12/fattori.py
python eq14/ricostruisci.py USA EU TR
python eq14/prima.py
python eq14/f7.py
python eq14/panieri.py
python eq14/rank.py
python eq14/ampio.py
python eq14/conti.py F
python eq14/conti.py P
python eq14/italia.py
python eq14/volume.py
python eq12/origine.py
python eq12/contesto.py
bash eq14/auto.sh
python eq14/rapporto.py
python eq14/verifica.py
