#!/bin/bash
set -euo pipefail
A=$(realpath "${1:?archivi}")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p tc
cp tc09/ingressi.sha256 tc/ingressi.sha256
sha256sum -c tc09/INGRESSI_PRIVATI.sha256
bash tc09/prepara.sh "$A"
python3 tc09/conto.py
python3 tc09/controlli.py prepare
python3 tc09/controlli.py
python3 tc09/mesi_h.py "$A"
sha256sum -c tc09/risultati.sha256
