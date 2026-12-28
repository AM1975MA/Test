#!/usr/bin/env bash
# Usare una directory nuova contenente W39, con i dati pregressi conservati separatamente.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
if [[ ${1:-} == --verifica || ${1:-} == --statistica ]];then
 sha256sum --quiet -c W39/codice.sha256 W39/privati.sha256 W39/esiti.sha256
 if [[ "$1" == --statistica ]];then
  python W39/statistica.py >W39/statistica.txt
  python W39/diagnosi39.py
 fi
 python W39/analisi.py
 python W39/analisiB.py
 sha256sum --quiet -c W39/esiti.sha256 W39/privati.sha256
 exit 0
fi
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W39/input.sha256")
if [[ ${2:-} != --preparato ]];then
 for d in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 W21N W23 W28 W29 W30 W31 W32 W33 W34 W35 W36 W37 W38 rebuild conto_TR;do
   if [[ -e "$d" ]];then echo "Usare una radice nuova, esiste $d"; exit 1;fi
 done
 for k in W21N W21 W23 W28 W29 W30 W31 W32 W33 W34 W35 W36 W37 W38;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
 bash W21/prepara.sh "$A"
fi
for k in W29 W30 W31 W32 W33 W34 W35 W36 W37 W38;do
 if [[ ! -f $k/consegna.sha256 ]];then
  { unzip -p "$A/Perseo_$k.zip" "Perseo_$k.pdf" | sha256sum | sed "s/  -$/  Perseo_$k.pdf/"; (cd "$A" && sha256sum "Perseo_$k.zip"); } > "$k/consegna.sha256"
 fi
done
sha256sum --quiet -c W21N/esiti.sha256 W21/esiti.sha256 W21/privati.sha256 W23/esiti.sha256 W23/privati.sha256 W28/esiti.sha256 W28/privati.sha256 W29/fonti.sha256 W29/esiti.sha256 W29/privati.sha256 W30/fonti.sha256 W30/esiti.sha256 W30/privati.sha256 W31/fonti.sha256
sha256sum --quiet -c W31/esiti.sha256 W31/privati.sha256 W32/esiti.sha256 W32/privati.sha256 W32/fonti.sha256 W33/fonti.sha256
sha256sum --quiet -c W33/esiti.sha256 W33/privati.sha256 W34/fonti.sha256
sha256sum --quiet -c W34/esiti.sha256 W34/privati.sha256 W35/fonti.sha256
sha256sum --quiet -c W35/esiti.sha256 W35/privati.sha256 W36/fonti.sha256 W36/codice.sha256
sha256sum --quiet -c W36/esiti.sha256 W36/privati.sha256 W37/fonti.sha256 W37/codice.sha256
sha256sum --quiet -c W37/esiti.sha256 W37/privati.sha256 W38/fonti.sha256 W38/codice.sha256
sha256sum --quiet -c W38/esiti.sha256 W38/privati.sha256 W39/fonti.sha256 W39/codice.sha256
mkdir -p W39/privato
python W39/stato39.py
python W39/stima39.py
python W39/motore39.py
python W39/omissioni39.py
python W39/affiancato.py
python W39/rami39.py
python W39/omissioniB.py
python W39/concentrazione39.py
python W39/statistica.py >W39/statistica.txt
python W39/diagnosi39.py
python W39/analisi.py
python W39/analisiB.py
sha256sum --quiet -c W39/esiti.sha256 W39/privati.sha256
echo 'Replica W39 verificata'
