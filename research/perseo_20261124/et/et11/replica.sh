#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p results
for step in previsione percorsi eventi statistiche diagnosi verifiche rapporto
do
  python3 -B "code/${step}.py"
done
