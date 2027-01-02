#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# Partire dalla radice di PR7 riprodotta, incluse le librerie locali PR5 e le risposte di priv8/tc.
mkdir -p pr8/out priv8/tc tmp8x/tri
(cd "$1"; echo '354f897f7e5f0bc0cf7427cf1cda96422bd1bc536dfa695a8b16aa3f37d2bad1  Perseo_G6B_TR_replica.zip' | sha256sum -c -)
unzip -qo "$1/Perseo_G6B_TR_replica.zip" -d tmp8x/tri
sha256sum --quiet -c pr8/input.sha256
for step in trasferisci temi taglia; do python3 "pr8/$step.py";done
for m in locale singoli gruppi; do
  for p in intero esclusi; do python3 pr8/isolato.py "$p" "$m"; done
  python3 pr8/isolato.py esclusi "$m" 1180
done
python3 pr8/riscontri.py
python3 pr8/verifiche.py
sha256sum -c pr8/output.sha256
sha256sum -c pr8/privato.sha256
