#!/bin/bash
# Dopo bash g1/run.sh, lanciare dalla stessa radice in una copia di lavoro privata.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
A="$(cd "${1:?Indicare la directory degli archivi Perseo}" && pwd)"
P=$PWD
[ ! -d g2priv ] || { echo "Usare una replica G1 senza G2";exit 1; }
mkdir g2priv
(cd "$A" && sha256sum --quiet -c "$P/g1/files.sha256")
sha256sum --quiet -c g1/risultati.sha256
bash g2/monte.sh "$A" &
id=$!
python g2/modelli.py
python g2/sintesi.py
wait "$id"
python g2/controlli.py
python g2/confronto.py
python g2/semplici.py
python g2/indici.py
if [ -f g2/risultati.sha256 ]; then sha256sum --quiet -c g2/risultati.sha256; fi
