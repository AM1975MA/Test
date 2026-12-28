#!/usr/bin/env bash
# Replica completa W29/W29B. Dalla radice che contiene W29.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W29/input.sha256")
if [[ ${2:-} != --preparato ]];then
  for d in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 W21N W23 W28 rebuild conto_TR;do
    if [[ -e "$d" ]];then echo "Usare una radice nuova, esiste $d"; exit 1;fi
  done
  for k in W21N W21 W23 W28;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
  bash W21/prepara.sh "$A"
fi
sha256sum --quiet -c W21N/esiti.sha256 W21/esiti.sha256 W21/privati.sha256 W23/esiti.sha256 W23/privati.sha256 W28/esiti.sha256 W28/privati.sha256 W29/fonti.sha256
mkdir -p W29/privato
python W29/prepara.py
python W29/calcolo29.py
python W29/individuale.py
python W29/risultati.py >W29/risultati.txt
python W29/intervalli.py >W29/intervalli.txt
python W29/controllo.py >W29/controllo.txt
python W29/mesi.py
python W29/esecuzione.py
sha256sum --quiet -c W29/esiti.sha256 W29/privati.sha256
echo 'Replica storica W29 verificata'
