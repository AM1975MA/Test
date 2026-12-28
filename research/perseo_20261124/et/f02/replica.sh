#!/usr/bin/env bash
# Da una directory nuova contenente F02 e il suo sottoalbero privato.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
export JOBS=${JOBS:-2}
sha256sum --quiet -c F02/codice.sha256 F02/privati.sha256 F02/esiti.sha256
if [[ ${1:-} == --verifica ]];then
 python F02/controlli.py verifica
 exit 0
fi
if [[ ${1:-} != --statistica ]];then
 A=$(realpath "$1")
 (cd "$A" && sha256sum --quiet -c "$OLDPWD/F02/input.sha256")
 if [[ ${2:-} != --preparato ]];then
  for d in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 W21N W23 W28 W29 W30 W31 rebuild conto_TR;do
   if [[ -e "$d" ]];then echo "Scegliere una nuova directory, esiste $d"; exit 1;fi
  done
  for k in W21N W21 W23 W28 W29 W30 W31;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
  bash W21/prepara.sh "$A"
 fi
 grep -v '  F01/' F02/fonti.sha256 | sha256sum --quiet -c -
 sha256sum --quiet -c W31/{esiti,privati}.sha256 W23/{esiti,privati}.sha256
 python F02/prevedi.py
 python F02/proposte.py
 python F02/prefisso.py
 python F02/conto_f02.py
 python F02/compatta.py
 python F02/sensibilita.py
fi
python F02/locale2.py
python F02/sintesi2.py
python F02/test2.py
python F02/intervalli.py
python F02/controlli.py
python F02/controlli.py verifica
sha256sum --quiet -c F02/privati.sha256 F02/esiti.sha256
echo "F02 verificato"
