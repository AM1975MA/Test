#!/usr/bin/env bash
# Usare una directory nuova contenente W37, con i dati pregressi conservati separatamente.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
if [[ ${1:-} == --verifica || ${1:-} == --statistica ]];then
 sha256sum --quiet -c W37/codice.sha256 W37/privati.sha256 W37/esiti.sha256
 if [[ "$1" == --statistica ]];then
  python W37/statistica.py >W37/statistica.txt
  python W37/diagnosi.py
 fi
 python W37/analisi.py
 sha256sum --quiet -c W37/esiti.sha256 W37/privati.sha256
 exit 0
fi
A=$(realpath "$1")
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W37/input.sha256")
if [[ ${2:-} != --preparato ]];then
 for d in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 W21N W23 W28 W29 W30 W31 W32 W33 W34 W35 W36 rebuild conto_TR;do
   if [[ -e "$d" ]];then echo "Usare una radice nuova, esiste $d"; exit 1;fi
 done
 for k in W21N W21 W23 W28 W29 W30 W31 W32 W33 W34 W35 W36;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
 bash W21/prepara.sh "$A"
fi
for k in W29 W30 W31 W32 W33 W34 W35 W36;do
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
mkdir -p W37/privato
python W37/effetti.py
sha256sum --quiet -c W37/effetti.sha256
python W37/previsione.py
sha256sum --quiet -c W37/prev.sha256
python W37/portafogli.py
python W37/protezione.py
python W37/omissioni.py
python W37/omissioniB.py
python W37/statistica.py >W37/statistica.txt
python W37/diagnosi.py
python W37/analisi.py
sha256sum --quiet -c W37/esiti.sha256 W37/privati.sha256
echo 'Replica W37 verificata'
