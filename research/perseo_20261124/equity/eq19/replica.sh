#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p tmp19
sha256sum --quiet -c eq19/input.sha256
python eq19/rank_extend.py
python eq19/rank_train.py USA EU NDCG
python eq19/rank_fuse.py
python eq19/audit_fit.py
python eq19/rank_audit.py
python eq19/scelte.py replica
python eq19/scelte.py base
python eq19/audit.py base
python eq19/scelte.py
python eq19/audit.py
python eq19/fonte_usa.py
python eq19/conto.py
python eq19/conto_estero.py
python eq19/conto_audit.py
python eq19/stat.py
python eq19/lettura.py
python eq19/ordini_coppia.py
python eq19/rapporto.py
