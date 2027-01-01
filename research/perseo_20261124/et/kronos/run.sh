#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
mkdir -p out private
if [[ "${1:-}" == "replay" ]]; then
    sha256sum --quiet -c previsioni.sha256
else
    : "${FONTE:?Radice contenente conto_TR e Perseo_F29}"
    : "${X6:?Percorso assoluto di Perseo_X6.zip}"
    python3 fetch.py
    python3 - <<'PY'
from pathlib import Path
from hashlib import sha256
import os
for row in Path('fonti.sha256').read_text().splitlines():
    digest,name=row.split()
    p=Path(os.environ['X6']) if name.endswith('.zip') else Path(os.environ['FONTE'])/name
    if sha256(p.read_bytes()).hexdigest()!=digest:raise ValueError(name)
PY
    python3 metrics.py null
    python3 inputs.py
    python3 metrics.py target
    python3 freeze_x6.py
    export MKL_NUM_THREADS=5 OMP_NUM_THREADS=5
    python3 kronos_adapter.py test | tee out/replica.txt
    python3 kronos_adapter.py
    MKL_NUM_THREADS=3 OMP_NUM_THREADS=3 python3 fintext.py
fi
python3 evaluate.py
python3 extra.py
python3 phases.py
python3 common.py
