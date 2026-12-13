#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PERSEO_Q:?archive Q with inputs, studio, sviluppo, strategia and prova}"
export PERSEO_ARC=${PERSEO_ARC:-.} PERSEO_WEIGHTS=${PERSEO_WEIGHTS:-.}
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p tmp results
python -c 'assert __debug__; import sys; assert sys.version_info[:2]==(3,12)'
python -m unittest -v test_unica
python ../hf_mensile/controls.py
python piani.py
python finestre.py
python simula.py
python direzione.py
python verifica_effetti.py
python valuta.py
(cd results && sha256sum --quiet -c SHA256SUMS)
