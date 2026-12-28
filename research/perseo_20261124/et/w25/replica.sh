#!/bin/bash
# Da una nuova directory contenente W25 e con i 16 ZIP in $1.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 JOBS=5
unset PYTHONOPTIMIZE
A=$(realpath "$1")
for k in W24 W21 D2 W19;do if [[ -d "$k" ]];then echo "Occorre una nuova directory per la replica";exit 1;fi;done
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W25/input.sha256")
mkdir -p W25/{privato,riepiloghi}
for k in W24 W21;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
sha256sum --quiet -c W21/privati.sha256
bash W21/prepara.sh "$A"
cp W17/privato/universo.csv W25/privato/
bash W25/ricostruisci.sh
python W25/test.py
bash W25/sensibilita.sh
for k in uscite incrocio attribuisci analisi ricalcoli verifica proposte prezzi liquidita;do
 python W25/$k.py
done
sha256sum --quiet -c W25/esiti.sha256
echo 'Replica verificata'
