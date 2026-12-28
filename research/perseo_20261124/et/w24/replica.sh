#!/bin/bash
# Estrarre il solo W24 senza privato, da una radice nuova con 15 archivi in $1.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
A=$(realpath "$1")
if [[ -d W24/privato || -d W19 || -d W21 || -d D2 ]]; then echo "Usare una radice nuova e W24 senza privato"; exit 1;fi
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W24/input.sha256")
unzip -qo "$A/Perseo_W21.zip" 'W21/*'
sha256sum --quiet -c W21/privati.sha256
bash W21/prepara.sh "$A"
python W21/prefissi.py >W24/prefissi.txt
python W24/stop.py
python W24/conti24.py
python W24/statistica.py >W24/statistica.txt
python W24/origini.py
python W24/revisione.py >W24/revisione.txt
python W24/esecuzione.py >W24/esecuzione.txt
python W24/valuta.py >W24/valuta.txt
python W24/verifica.py >W24/verifica.txt
sha256sum --quiet -c W24/esiti.sha256
sha256sum --quiet -c W24/privati.sha256
echo 'W24 e W24B replicati'
