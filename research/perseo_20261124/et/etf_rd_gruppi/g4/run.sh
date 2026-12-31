#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ -e g4priv/TR_FULL_prove.npz ]; then
  echo "Usare una cartella di calcolo pulita contenente solo g4/" >&2
  exit 1
fi
bash g4/prepara.sh "${1:?Indicare la cartella degli archivi Perseo}"
for step in motore attribuzione concentrazione lati anticipo riscontro rotazione dettaglio grafico rapporto; do
  echo "$step"
  python3 "g4/$step.py"
done
sha256sum --quiet -c g4/risultati.sha256
echo 'Tutte le tabelle coincidono'
