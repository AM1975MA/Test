#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PERSEO_WORK:?Cartella degli stati U110 e di corrette/*.npz}"
: "${INPUT_PERSEO:?Cartella dei cinque archivi di mercato}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in USA EU TR; do python verifica_fonti.py "$m"; done
python caratteristiche.py
python modelli_momenti.py full
python modelli_momenti.py prefix
python modelli_momenti.py controllo
python valuta.py
for m in USA EU TR; do python conto_momenti.py "$m" "$INPUT_PERSEO"; done
python valuta.py conti
