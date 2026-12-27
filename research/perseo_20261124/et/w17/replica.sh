#!/bin/bash
# Dalla radice che contiene W17, con 12 archivi privati in un'unica cartella.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A=$(realpath "$1")
mkdir -p W17/privato
(cd "$A" && sha256sum --quiet -c "$OLDPWD/W17/input.sha256")
unzip -qo "$A/Perseo_W16.zip" 'W16/*'
bash W16/replica.sh "$A" > W17/privato/replica.log 2>&1
sha256sum --quiet -c W16/esiti.sha256
python W17/universo.py "$A/OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip" > W17/censimento.log
bash W17/uno.sh FULL
python W17/coorti.py
printf '%s\n' {01..15}{A,B} | xargs -P "${JOBS:-2}" -n1 bash -ec 'bash W17/uno.sh "$0" > W17/privato/"$0".log 2>&1 && python W17/attribuzione.py "$0"'
python W17/risultati.py
python W17/controlli.py |tee W17/verifiche.log
sha256sum -c W17/esiti.sha256
