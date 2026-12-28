#!/usr/bin/env bash
# Usare una directory nuova contenente W36, con i dati pregressi conservati separatamente.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
if [[ ${1:-} == --verifica || ${1:-} == --statistica ]];then
 sha256sum --quiet -c W36/codice.sha256 W36/privati.sha256 W36/esiti.sha256
 if [[ "$1" == --statistica ]];then
  python W36/statistica.py >W36/statistica.txt
  python W36/analisi.py
  python W36/leggiC.py
  sha256sum --quiet -c W36/esiti.sha256 W36/privati.sha256
 fi
 python W36/controlla.py
 exit 0
fi
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W36/input.sha256")
if [[ ${2:-} != --preparato ]];then
 for d in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 W21N W23 W28 W29 W30 W31 W32 W33 W34 W35 rebuild conto_TR;do
   if [[ -e "$d" ]];then echo "Usare una radice nuova, esiste $d"; exit 1;fi
 done
 for k in W21N W21 W23 W28 W29 W30 W31 W32 W33 W34 W35;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
 bash W21/prepara.sh "$A"
fi
for k in W29 W30 W31 W32 W33 W34 W35;do
 if [[ ! -f $k/consegna.sha256 ]];then
  { unzip -p "$A/Perseo_$k.zip" "Perseo_$k.pdf" | sha256sum | sed "s/  -$/  Perseo_$k.pdf/"; (cd "$A" && sha256sum "Perseo_$k.zip"); } > "$k/consegna.sha256"
 fi
done
sha256sum --quiet -c W21N/esiti.sha256 W21/esiti.sha256 W21/privati.sha256 W23/esiti.sha256 W23/privati.sha256 W28/esiti.sha256 W28/privati.sha256 W29/fonti.sha256 W29/esiti.sha256 W29/privati.sha256 W30/fonti.sha256 W30/esiti.sha256 W30/privati.sha256 W31/fonti.sha256
sha256sum --quiet -c W31/esiti.sha256 W31/privati.sha256 W32/esiti.sha256 W32/privati.sha256 W32/fonti.sha256 W33/fonti.sha256
sha256sum --quiet -c W33/esiti.sha256 W33/privati.sha256 W34/fonti.sha256
sha256sum --quiet -c W34/esiti.sha256 W34/privati.sha256 W35/fonti.sha256
sha256sum --quiet -c W35/esiti.sha256 W35/privati.sha256 W36/fonti.sha256 W36/codice.sha256
mkdir -p W36/privato
python W36/stima.py
sha256sum --quiet -c W36/stime.sha256
python W36/conto36.py
python W36/esclusioni.py
python W36/azioni.py
python W36/statistica.py >W36/statistica.txt
python W36/analisi.py
python W36/diagnosi.py
python W36/supplemento.py
python W36/incroci.py
python W36/leggiC.py
python W36/controlla.py
sha256sum --quiet -c W36/esiti.sha256 W36/privati.sha256
echo 'Replica W36 verificata'
