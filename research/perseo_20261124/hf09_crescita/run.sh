#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PERSEO_Q:?Path to extracted Q research archive}"
export PERSEO_ARC=${PERSEO_ARC:-.} PERSEO_WEIGHTS=${PERSEO_WEIGHTS:-.}
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p tmp results
python -c 'assert __debug__; import sys; assert sys.version_info[:2]==(3,12)'
python piani09.py
python ../hf_mensile/controls.py
python -u -c 'from piani09 import accounts; accounts()'
python previsioni09.py
python confronti09.py
python conto09.py
python settimanale.py
python -m unittest -v test_crescita
(cd results && sha256sum --quiet -c SHA256SUMS)
