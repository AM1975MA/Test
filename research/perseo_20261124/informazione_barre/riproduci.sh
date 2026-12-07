#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PERSEO_WORK:?Directory con i tre stati U110 e le barre corrette}"
: "${INPUT_PERSEO:?Directory con i cinque archivi nativi}"
export PERSEO_PROJECT="${PERSEO_PROJECT:-$(cd .. && pwd)}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python estrai.py
python stima_barre.py
python segno.py stima
for m in USA EU TR; do
    python conti_barre.py "$m" "$INPUT_PERSEO"
    python segno.py "$m" "$INPUT_PERSEO"
done
python valuta_barre.py
python diagnostica.py
python valuta_segno.py
