#!/usr/bin/env bash
# Da una directory contenente W30, con gli archivi precedenti in una seconda directory.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
if [[ ${1:-} == --verifica ]];then
  sha256sum --quiet -c W30/esiti.sha256 W30/privati.sha256
  echo 'Pacchetto W30 integro'
  exit 0
fi
if [[ ${1:-} == --sintesi ]];then
  sha256sum --quiet -c W30/privati.sha256
  python W30/risultati30.py >W30/risultati.txt
  python W30/mesi30.py
  python W30/intervalli30.py >W30/intervalli.txt
  sha256sum --quiet -c W30/esiti.sha256 W30/privati.sha256
  echo 'Sintesi ricalcolata sui percorsi archiviati'
  exit 0
fi
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W30/input.sha256")
if [[ ${2:-} != --preparato ]];then
  for d in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 W21N W23 W28 W29 rebuild conto_TR;do
    if [[ -e "$d" ]];then echo "Usare una radice nuova, esiste $d"; exit 1;fi
  done
  for k in W21N W21 W23 W28 W29;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
  bash W21/prepara.sh "$A"
fi
if [[ ! -f W29/consegna.sha256 ]];then
  { unzip -p "$A/Perseo_W29.zip" Perseo_W29.pdf | sha256sum | sed 's/  -$/  Perseo_W29.pdf/'; (cd "$A" && sha256sum Perseo_W29.zip); } >W29/consegna.sha256
fi
sha256sum --quiet -c W21N/esiti.sha256 W21/esiti.sha256 W21/privati.sha256 W23/esiti.sha256 W23/privati.sha256 W28/esiti.sha256 W28/privati.sha256 W29/fonti.sha256 W29/esiti.sha256 W29/privati.sha256 W30/fonti.sha256
mkdir -p W30/privato
python W30/stop30.py
python W30/controlli.py
python W30/simula30.py
python W30/provaB.py
python W30/risultati30.py >W30/risultati.txt
python W30/mesi30.py
python W30/intervalli30.py >W30/intervalli.txt
python W30/audit30.py >W30/audit.txt
python W30/prova_passo.py >W30/passo.txt
python W30/lettura.py
python W30/episodi30.py >W30/omissioni.txt
sha256sum --quiet -c W30/esiti.sha256 W30/privati.sha256
echo 'Replica storica W30 verificata'
