#!/bin/bash
# Dalla radice contenente W23. Tenere i 16 ZIP privati in una cartella separata.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W23/input.sha256")
if [[ ${2:-} != --preparato ]];then
  for d in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 W21N rebuild conto_TR;do
    if [[ -e "$d" ]];then echo "Usare una radice nuova, esiste $d"; exit 1;fi
  done
  unzip -qo "$A/Perseo_W21N.zip" 'W21N/*'
  unzip -qo "$A/Perseo_W21.zip" 'W21/*'
  bash W21/prepara.sh "$A"
fi
sha256sum --quiet -c W21N/esiti.sha256 W21/esiti.sha256 W21/privati.sha256
mkdir -p W23/privato
python W23/stima.py
python W23/conti23.py
python W23/statistica.py >W23/statistica.txt
python W23/verifica.py >W23/verifica.txt
sha256sum --quiet -c W23/esiti.sha256 W23/privati.sha256
echo 'Replica storica W23 verificata'
