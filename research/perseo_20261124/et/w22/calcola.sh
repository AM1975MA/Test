#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
sha256sum --quiet -c W21/privati.sha256
sha256sum --quiet -c W21/esiti.sha256
python W22/diagnosi.py
python W22/analisi.py > W22/analisi.txt
python W22/episodio.py > W22/episodio.txt
python W22/verifica.py > W22/verifica.txt
python W22/lettura.py > W22/lettura.txt
