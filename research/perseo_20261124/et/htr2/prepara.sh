#!/usr/bin/env bash
# Da ht2 con gli archivi HTR1 nella cartella a fianco
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p out privati privati/tc
A=../verify/ETF
if [ -f ingressi.sha256 ];then sha256sum --quiet -c ingressi.sha256;fi
mkdir -p run
for m in USA EU;do ln -sfn "../../ht/ricalcolo/${m}_piani.npz" "run/${m}_piani.npz";done
for k in USA EU; do python -B ../ht/f08/mercato.py ../ht/origin/inputs . privati "$k";done
