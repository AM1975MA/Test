#!/bin/bash
# Dalla radice di replica nuova con W21N e una cartella separata di 15 ZIP.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
unset PYTHONOPTIMIZE
A=$(realpath "$1")
for folder in D2 W09 W10 W11 W13 W16 W17 W19 W20 W21 rebuild conto_TR; do
  if [[ -e "$folder" ]]; then echo "Usare una radice nuova, esiste $folder"; exit 1;fi
done
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W21N/input.sha256")
unzip -qo "$A/Perseo_W21.zip" 'W21/*'
sha256sum --quiet -c W21/esiti.sha256
sha256sum --quiet -c W21/privati.sha256
bash W21/prepara.sh "$A"
mkdir -p W21N/privato
python W21/prefissi.py >W21N/prefissi.txt
cmp W21N/prefissi.txt W21/prefissi.txt
python W21N/collaudo.py
python W21N/stop.py
python W21N/verifica.py
if [[ ! -e W21N/privato/apertura_gennaio.csv ]];then python W21N/registro.py --crea;fi
python W21N/test_registro.py
sha256sum --quiet -c W21N/esiti.sha256
echo 'Replica storica W21-N verificata'
