#!/bin/bash
# Da una directory nuova contenente W19, con i quattordici ZIP in una cartella separata.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
A=$(realpath "$1")
if [ -d W19/privato/ris ] || [ -d W19/privato/piani ]; then echo "Usare una copia pulita per escludere cache di calcolo."; exit 1; fi
mkdir -p W19/privato
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W19/input.sha256")
for k in W16 W17;do unzip -qo "$A/Perseo_$k.zip" "$k/*";done
unzip -qo "$A/Perseo_W18.zip" 'W18/esclusioni.csv' 'W18/privato/esclusioni/W17/privato/T123/*'
sha256sum --quiet -c W17/esiti.sha256
bash W16/replica.sh "$A" > W19/privato/replica16.log 2>&1
for prog in universi revisore piani conti isola statistica verifica prefissi sensibilita;do
 python -B W19/"$prog".py >W19/privato/"$prog".log 2>&1 || { tail -30 W19/privato/"$prog".log;exit 1; }
 tail -2 W19/privato/"$prog".log
done
sha256sum -c W19/esiti.sha256
