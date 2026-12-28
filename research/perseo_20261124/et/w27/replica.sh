#!/usr/bin/env bash
# Da una directory pulita che contenga la cartella W27.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE W27B
src="$(realpath "${1:?Indicare la directory con i quattro archivi di origine}")"
manifest="$(realpath W27/input.sha256)"
(cd "$src" && sha256sum -c "$manifest")
mkdir -p W27/{riepiloghi,privato} D2/inputs
unzip -oq "$src/Perseo_F29_Ricerca.zip" 'Perseo_F29/frozen/corrette/*.npz' -d D2/inputs
unzip -oq "$src/Perseo_W19.zip" W19/privato/settori.csv
unzip -oq "$src/Perseo_W25.zip" W25/privato/universo.csv
unzip -oq "$src/Perseo_W26.zip" W26/privato/settori.csv.gz
python -B W27/pannello.py
python -B W27/annidato.py
python -B W27/risultati.py
W27B=1 python -B W27/annidato.py
python -B W27/forza.py
sha256sum --quiet -c W27/privati.sha256
sha256sum --quiet -c W27/esiti.sha256
echo 'Replica verificata'
