#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p out private
if [[ "${1:-replay}" == full ]]; then
  bash ripristina.sh "${2:?Percorso degli undici archivi originali}"
  python3 conto.py
  python3 segnali.py
  python3 simula.py
  python3 robustezza.py
  python3 diagnosi.py
  python3 extra.py
  if [[ -f private/risposte.json ]];then python3 verifica_tc.py;else python3 verifica_tc.py crea; echo "TradingCalc richiede le risposte storiche nell'archivio privato." >&2;fi
else
  sha256sum --quiet -c percorsi.sha256
  python3 robustezza.py
  python3 extra.py replay
  python3 verifica_tc.py
fi
python3 verifica_esiti.py
python3 rapporto.py
sha256sum --quiet -c tabelle.sha256
