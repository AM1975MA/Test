#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
if [ "$#" -ne 1 ]; then echo "bash x7/run.sh /percorso/Perseo_X6.zip"; exit 2; fi
echo "45a4cc7615f2cfef13882ba736aa99c5122a34a77f35a84e6587777f1918aa19  $1" | sha256sum -c -
if [ ! -d prev ]; then unzip -q "$1" -d prev; fi
python x7/null.py
python x7/panel.py
python x7/study.py
python x7/extension.py
python x7/freeze.py --test
# La chiamata al servizio è archiviata, la replica non trasmette dati.
if test -f private7/risposta.json; then python x7/tc.py; else echo "Senza archivio privato il controllo TradingCalc resta quello depositato"; fi
(cd x7 && sha256sum -c attesi.sha256)
