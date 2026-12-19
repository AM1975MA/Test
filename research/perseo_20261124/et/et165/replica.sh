#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c et165/inputs.sha256
sha256sum --quiet -c et164/inputs.sha256
sha256sum --quiet -c et164/locked.sha256
for m in USA EU TR;do
 python et165/make.py "$m"
 python et165/learn.py "$m"
done
sha256sum --quiet -c et165/locked.sha256
for m in USA EU TR;do
 python et165/score.py "$m"
 python et165/risk.py "$m"
 python et165/extra.py "$m"
done
python et165/readout.py
sha256sum --quiet -c et165/results.sha256
