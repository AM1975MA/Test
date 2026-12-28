#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 JOBS=6
for v in KO K O;do
 python W25/escludi.py "$v" fit
 python W25/escludi.py "$v" conti
done
