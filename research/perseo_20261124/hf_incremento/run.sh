#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PERSEO_ARC:?archive with studio/rank_study.py}"
: "${PERSEO_Q:?archive Q with inputs, studio, sviluppo, strategia and prova}"
export PERSEO_WEIGHTS=${PERSEO_WEIGHTS:-.}
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p tmp results
python -c 'assert __debug__; import sys; assert sys.version_info[:2]==(3,12)'
python ../hf_mensile/controls.py
python fit02.py
WORKERS=${WORKERS:-5} python ../hf_mensile/portfolio.py
python prefix02.py
python scoring.py
python accounts.py
python risk02.py
python tilt02.py
python verify02.py
(cd results && sha256sum --quiet -c SHA256SUMS)
