#!/bin/bash
set -euo pipefail
A=$(realpath "${1:?Indicare la cartella degli archivi Perseo}")
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
bash x8/setup.sh "$A"
cd tmp8
for job in core europa sim ; do python3 ../x8/"$job".py ; done
python3 ../x8/sim.py EU
for job in control analysis attrib estratti ; do python3 ../x8/"$job".py ; done
if [[ -f ../private8/tc_EU_21_out.json ]]; then
    python3 ../x8/riscontro.py
else
    echo "Risposte storiche TradingCalc assenti. Riscontro supplementare omesso."
fi
