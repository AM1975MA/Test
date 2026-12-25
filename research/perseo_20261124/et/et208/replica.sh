#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# Eseguire in una nuova copia della replica ET207 completa. Vedi README.md.
sha256sum --quiet -c et208/input.sha256
python et208/selettore.py
python et208/annidamento.py
python et208/audit.py
python et208/conto/freno.py
python et208/conto/orologi.py
python et208/conto/verifica.py
python et208/f7/estrai.py
if [[ -n "${1:-}" ]];then
  bash et208/f7/ricalcola.sh
  bash et208/storia/replica.sh "$1"
fi
python et208/simula.py
python et208/misure.py
python et208/settori.py
if [[ -n "${1:-}" ]];then python et208/precisione.py; fi
python et208/conto/prefissi.py
python et208/conto/esecuzione.py
python et208/rapporto.py
