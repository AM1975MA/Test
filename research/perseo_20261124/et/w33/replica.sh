#!/usr/bin/env bash
# Da una directory contenente W33. Specificare la directory dei 22 archivi storici.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
export PYTHONPATH="$PWD/W33/supporto${PYTHONPATH:+:$PYTHONPATH}"
if [[ ${1:-} == --verifica ]];then
 sha256sum --quiet -c W33/esiti.sha256 W33/privati.sha256
 echo "Integrità W33 verificata"
 exit 0
fi
if [[ ${1:-} == --statistica ]];then
 sha256sum --quiet -c W33/privati.sha256
 python W33/stat33.py >W33/statistica.txt
 sha256sum --quiet -c W33/esiti.sha256
 echo "Intervalli e criteri replicati"
 exit 0
fi
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W33/input.sha256")
if [[ ${2:-} != --preparato ]];then
 for d in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 W21N W23 W28 W29 W30 W31 W32 rebuild conto_TR;do
   if [[ -e "$d" ]];then echo "Usare una radice nuova, esiste $d"; exit 1;fi
 done
 for k in W21N W21 W23 W28 W29 W30 W31 W32;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
 bash W21/prepara.sh "$A"
fi
for k in W29 W30 W31 W32;do
 if [[ ! -f $k/consegna.sha256 ]];then
  { unzip -p "$A/Perseo_$k.zip" "Perseo_$k.pdf" | sha256sum | sed "s/  -$/  Perseo_$k.pdf/"; (cd "$A" && sha256sum "Perseo_$k.zip"); } > "$k/consegna.sha256"
 fi
done
sha256sum --quiet -c W21N/esiti.sha256 W21/esiti.sha256 W21/privati.sha256 W23/esiti.sha256 W23/privati.sha256 W28/esiti.sha256 W28/privati.sha256 W29/fonti.sha256 W29/esiti.sha256 W29/privati.sha256 W30/fonti.sha256 W30/esiti.sha256 W30/privati.sha256 W31/fonti.sha256
sha256sum --quiet -c W31/esiti.sha256 W31/privati.sha256 W32/esiti.sha256 W32/privati.sha256 W32/fonti.sha256 W33/fonti.sha256
mkdir -p W33/privato
python W33/stima.py
python W33/motore.py
python W33/ramo.py
python W33/lettura33.py
python W33/stat33.py >W33/statistica.txt
python W33/diagnosi.py
python W33/indipendenza.py
sha256sum --quiet -c W33/esiti.sha256 W33/privati.sha256
echo "Replica W33 verificata"
