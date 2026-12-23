#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c sc/input.sha256
unzip -oq data/ETF/Perseo_ET165.zip 'et165/*.npz'
unzip -oq data/ETF/Perseo_ET172.zip 'et172/*20.npy'
unzip -oq data/ETF/Perseo_L04S4.zip 'priv2/*.npz' 'priv3/y*.npy' 'priv4/*.npz' 'priv4/confirm*.npy' 's3/log*.csv'
for m in TR USA EU; do python sc/forecast.py "$m"; done
sha256sum -c sc/locked.sha256
for step in score extra coverage check audit_sc audit_c; do python "sc/$step.py"; done
