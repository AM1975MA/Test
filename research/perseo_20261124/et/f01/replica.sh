#!/usr/bin/env bash
# Estrarre lo ZIP in una directory nuova. Operare dalla radice che contiene F01.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
export JOBS=${JOBS:-4}
sha256sum --quiet -c F01/codice.sha256 F01/privati.sha256 F01/esiti.sha256
if [[ ${1:-} == --verifica ]];then
 python F01/chiusura.py
 exit 0
fi
if [[ ${1:-} != --statistica ]];then
 A=$(realpath "$1")
 (cd "$A" && sha256sum --quiet -c "$OLDPWD/F01/input.sha256")
 if [[ ${2:-} != --preparato ]];then
  for d in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 W21N W23 W28 W29 W30 W31 W32 W33 W34 W35 W36 W37 W38 W39 W40 rebuild conto_TR;do
   if [[ -e "$d" ]];then echo "Usare una radice nuova, esiste $d"; exit 1;fi
  done
  for k in W21N W21 W23 W28 W29 W30 W31 W32 W33 W34 W35 W36 W37 W38 W39 W40;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
  bash W21/prepara.sh "$A"
 fi
 for k in W29 W30 W31 W32 W33 W34 W35 W36 W37 W38 W39 W40;do
  if [[ ! -f $k/consegna.sha256 ]];then
   { unzip -p "$A/Perseo_$k.zip" "Perseo_$k.pdf" | sha256sum | sed "s/  -$/  Perseo_$k.pdf/"; (cd "$A" && sha256sum "Perseo_$k.zip"); } > "$k/consegna.sha256"
  fi
 done
 sha256sum --quiet -c F01/fonti.sha256 W{31..40}/{privati,esiti}.sha256 W{36..40}/codice.sha256 W40/fonti.sha256
 python F01/derivati.py
 python F01/origine.py BP
 python F01/origine.py B
 python F01/verifica.py
 python F01/conti_f01.py
 python F01/archivi_f01.py
 python F01/riesame.py
 python F01/compact.py
fi
python F01/metodi.py
python F01/multipli.py
python F01/intervalli.py
python F01/sintesi_f01.py
python F01/chiusura.py
sha256sum --quiet -c F01/esiti.sha256 F01/privati.sha256
echo "F01 verificato"
