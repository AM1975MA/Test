#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p results
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for step in previsione conti15 residui diagnosi controlli sensibilita analisi verifica rapporto
do
  echo "$step"
  python3 -B "code/${step}.py"
done
