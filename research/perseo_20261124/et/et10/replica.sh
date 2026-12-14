#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p results
for stage in stima10 conti10 misure10 verifica10 rapporto10
do
  python3 -B "code/${stage}.py"
done
