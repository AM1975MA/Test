#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
sha256sum -c INPUT.sha256
for step in base modelli valuta eventi placebo controlli verifica rapporto
do
  python3 -B "codice/$step.py"
done
