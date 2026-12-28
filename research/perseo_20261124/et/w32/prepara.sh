#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
mkdir -p W32/privato
sha256sum --quiet -c W31/esiti.sha256 W31/privati.sha256 W31/fonti.sha256 W30/fonti.sha256 W32/fonti.sha256
sed 's@W31/privato@W32/privato@g' W31/stop31.py | python -
sed 's@W31/privato@W32/privato@g' W31/avvio.py | python -
for f in W32/privato/{seg_*,distanze/*}.npz;do cmp "$f" "${f/W32/W31}";done
cmp W32/avvio.csv W31/avvio.csv
echo 'Avvio, distanze e segnali rigenerati e coincidenti'
