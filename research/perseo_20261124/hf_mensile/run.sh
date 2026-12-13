#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PERSEO_ARC:?archive with studio/rank_study.py}"
: "${PERSEO_Q:?archive with inputs, studio, sviluppo, strategia}"
: "${PERSEO_WEIGHTS:?directory for the model checkpoints}"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p tmp results
python -c 'assert __debug__; import sys; assert sys.version_info[:2]==(3,12)'
python models.py
export HF_HUB_OFFLINE=1
python setup_data.py
python controls.py
for m in chr toto exa large; do
  python inference.py "$m"
done
python fit.py
python prefix.py
python prediction.py
WORKERS=${WORKERS:-5} python portfolio.py
python evaluate.py
python d2.py
python publish.py
python dashboard.py
