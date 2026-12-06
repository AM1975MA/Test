#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PERSEO_WORK:?Cartella degli stati full/prefix U110 e di corrette/*.npz}"
: "${INPUT_PERSEO:?Cartella dei cinque archivi di mercato}"
export PERSEO_RESEARCH="${PERSEO_RESEARCH:-$(cd .. && pwd)}"
export PERSEO_PROJECT="${PERSEO_PROJECT:-$PERSEO_RESEARCH}"
export PERSEO_ECON="${PERSEO_ECON:-$PERSEO_RESEARCH/econofisica}"
export PERSEO_PARENT="${PERSEO_PARENT:-$PERSEO_RESEARCH/previsione_sfida}"
export PERSEO_PERDITE="${PERSEO_PERDITE:-$PERSEO_RESEARCH/selezione_perdite}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in USA EU TR; do
    python replay_condizioni.py "$m" "$INPUT_PERSEO"
    python scomponi.py "$m" "$INPUT_PERSEO"
done
python attribuzione.py
python controfattuale_tr.py "$INPUT_PERSEO"
