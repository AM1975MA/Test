#!/bin/bash
# Dalla radice contenente W18 e la replica W17, incluse le cartelle private.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ -e W18/privati.sha256 ]; then sha256sum --quiet -c W18/privati.sha256; fi
if [ "${1:-}" = completo ]; then python W18/esclusioni.py; fi
python W18/espandi.py > W18/privato/ulteriori.log
python W18/dati.py
python W18/simulazione.py
python W18/statistiche.py
python W18/controlli.py
mkdir -p /mnt/data
python W18/volumi.py
python W18/corea.py
python W18/solo.py
python W18/grafici.py
python W18/verifica_finale.py
if [ -e W18/esiti.sha256 ]; then sha256sum --quiet -c W18/esiti.sha256; fi
