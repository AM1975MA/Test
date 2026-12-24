#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c p15/sources.sha256
unzip -oq src/ETF/Perseo_L04P6.zip
unzip -oq src/ETF/Perseo_L04P14.zip
sha256sum --quiet -c p14/manifest.sha256
python -B p15/prepare.py
sha256sum --quiet -c p15/locked.sha256
for step in score check pullback robust placebo; do python -B p15/$step.py; done
sha256sum --quiet -c p15/results.sha256
echo REPLICA_OK
