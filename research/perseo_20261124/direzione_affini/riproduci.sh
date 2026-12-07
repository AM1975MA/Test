#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PERSEO_WORK:?Directory con stati U110 e barre corrette}"
: "${INPUT_PERSEO:?Directory con i cinque archivi nativi}"
export PERSEO_PROJECT="${PERSEO_PROJECT:-$(cd .. && pwd)}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python affini.py
python stima_affini.py stima
python controlli.py
for m in USA EU TR; do
    python stima_affini.py "$m" "$INPUT_PERSEO"
done
python valida_affini.py
