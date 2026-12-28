#!/bin/bash
# Dalla directory superiore a W28 con i 17 archivi in una cartella separata.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W28/input.sha256")
if [[ ${2:-} != --preparato ]];then
  for d in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 W21N W23 rebuild conto_TR;do
    if [[ -e "$d" ]];then echo "Usare una radice nuova, esiste $d"; exit 1;fi
  done
  for k in W21N W21 W23;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
  bash W21/prepara.sh "$A"
fi
sha256sum --quiet -c W21N/esiti.sha256 W21/esiti.sha256 W21/privati.sha256 W23/esiti.sha256 W23/privati.sha256 W28/fonti.sha256
mkdir -p W28/privato
python W28/base.py
python W28/simula.py
python W28/statistica.py >W28/statistica.txt
python W28/apertura.py
python W28/vigilia.py
python W28/sintesi.py >W28/sintesi.txt
python W28/capienza.py
python W28/audit.py >W28/audit.txt
sha256sum --quiet -c W28/esiti.sha256 W28/privati.sha256
echo 'Replica storica W28 verificata'
