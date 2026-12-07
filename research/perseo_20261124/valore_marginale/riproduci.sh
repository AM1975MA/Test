#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PERSEO_WORK:?Directory con stati U110 e barre corrette}"
: "${INPUT_PERSEO:?Directory con i cinque archivi nativi}"
export PERSEO_PROJECT="${PERSEO_PROJECT:-$(cd .. && pwd)}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in USA EU TR; do
    for span in full prefix; do
        python episodi_netti.py "$m" "$span" "$INPUT_PERSEO"
    done
done
python stima.py
for m in USA EU TR; do
    python replay_valore.py "$m" "$INPUT_PERSEO"
    python diagnosi_media.py "$m" "$INPUT_PERSEO"
    python diagnosi_spazio.py "$m" "$INPUT_PERSEO"
done
python valuta.py
