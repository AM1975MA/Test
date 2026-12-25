#!/usr/bin/env bash
# Da una copia privata di W02 preparata secondo RIPRISTINO.md.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c W03/fonti.sha256
for m in TR USA EU; do
 export AREA="$m"
 python W03/check_R.py
 python W03/prova.py
 python W03/diagnosi.py
 python W03/robustezza.py
done
python W03/pari.py
python W03/statistica.py
python W03/orologi.py
python W03/secondo.py
python W03/audit.py TR USA EU
python W03/wolfram.py
if [[ "${LEAN:-0}" == 1 ]]; then bash W03/lean/lancia.sh; fi
python W03/lean/confronta.py
python W03/rapporto.py
