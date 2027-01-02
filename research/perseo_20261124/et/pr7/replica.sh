#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# Eseguire dopo PR6 nella stessa radice, con richieste e risposte archiviate in priv7/tc.
mkdir -p pr7/out priv7/tc
sha256sum --quiet -c pr7/input.sha256
for step in quando nome incroci conferma simili controllo verifiche; do
  echo "PR7 $step"
  python3 "pr7/$step.py"
done
sha256sum --quiet -c pr7/output.sha256
