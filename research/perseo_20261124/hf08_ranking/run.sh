#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PERSEO_Q:?Q root}" "${PERSEO_ARC:?archive with P01 roster corrections}" "${HF08_ARCHIVES:?directory containing the three original score archives}"
export PERSEO_WEIGHTS=${PERSEO_WEIGHTS:-.}
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p tmp results
python -c 'assert __debug__; import sys; assert sys.version_info[:2]==(3,12)'
python sorgenti.py
python scelta.py
python ../hf_mensile/controls.py
python conti.py
python verifica.py
python avvisi.py
python conto08.py
python -m unittest -v test_ranking
(cd results && sha256sum --quiet -c SHA256SUMS)
