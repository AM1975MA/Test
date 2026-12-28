#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
export JOBS=${JOBS:-2}
unset PYTHONOPTIMIZE RIESAME PROBE
(cd riferimento && sha256sum --quiet -c esiti.sha256)
if [[ ${1:-} == --verifica ]]; then
    sha256sum --quiet -c pacchetto.sha256
    python3 pannello.py
    exit 0
fi
[[ ${1:-} == --calcola ]] || { echo "Usare --verifica o --calcola"; exit 2; }
python3 verifica.py
python3 pannelli.py 40 39 38 37 36 35 34 33 32 31
python3 riscontro.py
python3 bande.py
python3 estendi.py
python3 replica.py
for m in TR USA EU; do
    python3 integrale.py "$m"
    RIESAME=1 python3 replica.py "$m"
done
python3 chiudi.py
python3 corrispondenza.py
python3 pannello.py
